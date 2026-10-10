#pragma once
#include "ReadSelf.hpp"
#include "../module_lease/Lease.hpp"
#include "../module_lease/Metadata.hpp"
#include <chrono>
#include <cstring>
#include <functional>
#include <memory>
#include <sstream>
#include <string>

namespace match_snapshot {
struct ImageDefinition { const char* path; const char* anchor; std::uint64_t anchor_offset;
    const char* uuid_hex; std::size_t header_extent; };
struct RangeDefinition { const char* label; unsigned image; std::uint64_t offset, extent;
    const char* expected_hex; }; // nullptr means a live slot, never encoded disk bytes.
inline std::string Hex(const std::vector<unsigned char>& bytes) {
    static constexpr char digits[]="0123456789abcdef";
    std::string out; out.reserve(bytes.size()*2);
    for (auto b:bytes) { out.push_back(digits[b>>4]); out.push_back(digits[b&15]); }
    return out;
}
struct Observation { std::string rows; std::vector<std::vector<unsigned char>> bytes; };
class Episode {
    std::unique_ptr<module_lease::Lease> leases_[2];
    std::unique_ptr<module_lease::Lease> personality_;
    const ImageDefinition* definitions_;
    module_lease::Metadata metadata_[2];
    std::uint64_t bases_[2]{};
    std::chrono::steady_clock::time_point stop_ = std::chrono::steady_clock::now()+std::chrono::seconds(10);
    std::function<bool()> allowed_;
    bool closed_=false;
    std::size_t active_range_=37;
    std::vector<unsigned char> last_sample_;
    void CheckTime() const {
        Require(allowed_() && std::chrono::steady_clock::now()<stop_, "snapshot deadline/reentry refused");
    }
public:
    std::size_t ActiveRange() const { return active_range_; }
    std::string LastSampleHex() const { return Hex(last_sample_); }
    Episode(const ImageDefinition* definitions, std::function<bool()> allowed):
        definitions_(definitions), allowed_(std::move(allowed)) {
        for (unsigned i=0;i<2;++i) {
            CheckTime(); const auto& d=definitions_[i];
            leases_[i]=std::make_unique<module_lease::Lease>(d.path);
            const auto anchor=leases_[i]->Symbol(d.anchor); // Attribution only.
            Dl_info info{};
            Require(dladdr(anchor,&info) && info.dli_fbase && info.dli_fname &&
                    std::strcmp(info.dli_fname,d.path)==0, "snapshot image attribution refused");
            bases_[i]=reinterpret_cast<std::uintptr_t>(info.dli_fbase);
            Require(reinterpret_cast<std::uintptr_t>(anchor)>=bases_[i] &&
                    reinterpret_cast<std::uintptr_t>(anchor)-bases_[i]==d.anchor_offset &&
                    d.header_extent<=per_range_limit && bases_[i]<=UINT64_MAX-d.header_extent,
                    "snapshot anchor/header refused");
            const auto header=ReadDiagnosticSelf({bases_[i],bases_[i]+d.header_extent},bases_[i],d.header_extent);
            metadata_[i]=module_lease::Parse(header.bytes.data(),header.bytes.size(),bases_[i]);
            mach_header_64 mh{}; std::memcpy(&mh,header.bytes.data(),sizeof(mh));
            const auto& u=metadata_[i].uuid;
            Require(mh.cpusubtype==0 && Hex(std::vector<unsigned char>(u.begin(),u.end()))==d.uuid_hex,
                    "snapshot architecture/UUID refused");
        }
        // The file reference names libc++; its actual re-export target is recorded,
        // never assumed to be an implementation in that image.
        personality_=std::make_unique<module_lease::Lease>("/usr/lib/libc++.1.dylib");
        CheckTime();
    }
    std::uint64_t Base(unsigned i) const { Require(i<2,"snapshot image index"); return bases_[i]; }
    Observation Capture(const RangeDefinition* ranges, std::size_t count, std::uint64_t match) {
        Require(count==37 && match==bases_[0]+0x42554,"snapshot call/manifest refused");
        Observation out; std::ostringstream rows;
        std::uint64_t total=0;
        for (std::size_t i=0;i<count;++i) {
            active_range_=i; last_sample_.clear();
            CheckTime(); const auto& r=ranges[i];
            Require(r.image<2 && r.extent && r.extent<=per_range_limit &&
                    r.extent<=32768-total && r.offset<=UINT64_MAX-bases_[r.image],"snapshot range refused");
            total+=r.extent; const auto address=bases_[r.image]+r.offset;
            Envelope envelope{}; unsigned matches=0;
            for (const auto& e:metadata_[r.image].readable)
                if (e.begin<=address && address<e.end && r.extent<=e.end-address) {
                    envelope={e.begin,e.end}; ++matches;
                }
            Require(matches==1,"snapshot segment envelope refused");
            const auto sample=ReadDiagnosticSelf(envelope,address,r.extent);
            last_sample_=sample.bytes;
            const auto hex=Hex(sample.bytes);
            Require(!r.expected_hex || hex==r.expected_hex,"snapshot file bytes differ");
            rows << "r" << i << "=" << r.image << ',' << r.offset << ',' << r.extent << ',' << hex
                 << ',' << sample.before.begin << ',' << sample.before.size << ',' << sample.before.protection
                 << ',' << sample.after.begin << ',' << sample.after.size << ',' << sample.after.protection << '\n';
            if (!r.expected_hex) {
                Require(r.extent==8,"snapshot slot width refused");
                std::uint64_t pointer=0; std::memcpy(&pointer,sample.bytes.data(),8);
                std::uint64_t expected=0;
                if (r.image==0 && r.offset==0xb4500) expected=bases_[1]+0xf674;
                else if (r.image==0 && r.offset==0xb44e0) expected=bases_[1]+0xfe30;
                else {
                    Require(r.image==1 && r.offset==0xcd578,"snapshot slot identity refused");
                    expected=reinterpret_cast<std::uintptr_t>(personality_->Symbol("__gxx_personality_v0"));
                }
                Require(pointer==expected && pointer,"snapshot bound target differs");
                Dl_info info{};
                Require(dladdr(reinterpret_cast<const void*>(pointer),&info) && info.dli_fbase &&
                        info.dli_fname && info.dli_sname,"snapshot target attribution refused");
                const auto leaf=QueryLeaf(pointer);
                const auto mapping=leaf.mapping;
                Require(Covers(mapping,pointer,1) && (mapping.protection&VM_PROT_EXECUTE),
                        "snapshot target mapping refused");
                if (r.image==0) Require(reinterpret_cast<std::uintptr_t>(info.dli_fbase)==bases_[1] &&
                    std::strcmp(info.dli_fname,definitions_[1].path)==0,"snapshot FLT provider differs");
                else Require(std::strcmp(info.dli_sname,"__gxx_personality_v0")==0,
                    "snapshot personality symbol differs");
                const auto path_length=strnlen(info.dli_fname,4096);
                const auto symbol_length=strnlen(info.dli_sname,4096);
                Require(path_length && path_length<4096 && symbol_length && symbol_length<4096,
                    "snapshot attribution length refused");
                rows << "b" << i << "=" << pointer << ',' << reinterpret_cast<std::uintptr_t>(info.dli_fbase)
                     << ',' << Hex(std::vector<unsigned char>(info.dli_fname,info.dli_fname+path_length))
                     << ',' << Hex(std::vector<unsigned char>(info.dli_sname,info.dli_sname+symbol_length))
                     << ',' << mapping.begin << ',' << mapping.size << ',' << mapping.protection
                     << ',' << leaf.depth << '\n';
            }
            out.bytes.push_back(sample.bytes);
        }
        Require(total==3340,"snapshot total differs"); CheckTime(); out.rows=rows.str();
        Require(out.rows.size()<=24576,"snapshot journal budget refused"); return out;
    }
    // Called only after the Backend's suites have released. Attempt every close.
    bool Close() noexcept {
        if (closed_) return false; closed_=true; bool okay=true;
        try { if (personality_ && personality_->Close()) okay=false; } catch (...) { okay=false; }
        for (int i=1;i>=0;--i) try { if (leases_[i] && leases_[i]->Close()) okay=false; } catch (...) { okay=false; }
        return okay;
    }
};
}
