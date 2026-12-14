// Separate public-SDK startup calibration. Inert unless explicitly activated.
#include "AEConfig.h"
#include "AE_GeneralPlug.h"
#include "CalibrationCore.hpp"
#include "MarkerIdentity.hpp"
#include "MarkerStartupState.hpp"
#include "NameProjection.hpp"
#include "ColorPreparation.hpp"
#include "AsyncFrameCapture.hpp"
#ifdef AEHL_GENERIC_BRIDGE
#include "../marker_bridge/GenericSource.hpp"
#ifdef AEHL_GENERIC_RUNTIME
#include "GenericCandidate.hpp"
#ifdef AEHL_REQUIRE_ABSENCE
#ifndef AEHL_GENERIC_SLOTSET
#error Absence probe requires the slot set
#endif
#include "../marker_bridge/GenericAbsence.hpp"
#endif
#ifdef AEHL_GENERIC_UNIVERSAL
#include "SimplestProjectBridge.hpp"
#include "GenericMotion.hpp"
#ifdef AEHL_GENERIC_PROJECT
#include "GenericProject.hpp"
#include "GenericProjectHost.hpp"
#endif
#endif
#endif
#include "GenericConfig.hpp"
#include "EffectPicker.hpp"
#ifdef AEHL_RSMB_MOTION
#include "MotionScene.hpp"
#endif
#endif
#include "QueueControl.hpp"
#if defined(AEHL_PIPL_BRIDGE) && !defined(AEHL_MARKER_BRIDGE)
#error PiPL-only guest requires the marker bridge
#endif
#ifdef AEHL_RSMB_MOTION
#if !defined(AEHL_REFERENCE_QUEUE) || defined(AEHL_MARKER_BRIDGE) || defined(AEHL_SKELETON) || defined(AEHL_SIMPLEST)
#error RSMB requires an exclusive native reference queue
#endif
#include "RsmbMotion.hpp"
#if defined(AEHL_SCENE_PAIR) || defined(AEHL_SCENE_RETIME) || defined(AEHL_SCENE_GLOW) || defined(AEHL_GENERIC_SLOTSET)
#define AEHL_EXTENDED_SCENE 1
#include "SlotMotion.hpp"
#ifdef AEHL_PICK_RENDER
#if !defined(AEHL_REQUIRE_ABSENCE) || !defined(AEHL_GENERIC_RUNTIME) || defined(AEHL_SCENE_PAIR)
#error Picker rendering requires an isolated runtime slot set
#endif
#include "PickRender.hpp"
#elif defined(AEHL_REQUIRE_ABSENCE) && !defined(AEHL_SCENE_PAIR)
#include "IsolatedGlow.hpp"
#endif
#include "../marker_bridge/GenericCapabilities.hpp"
#endif
#include "SimplestAbsence.hpp"
#include "../../agent/native/MarkerImage.hpp"
#endif
#ifdef AEHL_SIMPLEST_PROJECT
#if !defined(AEHL_SIMPLEST_BRIDGE) || defined(AEHL_SIMPLEST_HOT) || defined(AEHL_SIMPLEST_ABSENCE)
#error Project requires an exclusive Simplest bridge
#endif
#include "SimplestProject.hpp"
#include "SimplestProjectSelection.hpp"
#include "SimplestProjectBridge.hpp"
#include "SimplestPanel.hpp"
#endif
#if defined(AEHL_SIMPLEST_BRIDGE) && !defined(AEHL_SIMPLEST)
#error Simplest bridge requires the Simplest profile
#endif
#if defined(AEHL_SIMPLEST_ABSENCE) || defined(AEHL_SIMPLEST_HOT)
#ifndef AEHL_SIMPLEST_BRIDGE
#error The Simplest startup check requires the Simplest bridge
#endif
#define AEHL_CHECK_EMPTY_DESTINATION 1
#include "SimplestAbsence.hpp"
#endif
#ifdef AEHL_SIMPLEST_HOT
#ifdef AEHL_SIMPLEST_ABSENCE
#error Installation cannot be enabled in the read-only observer
#endif
#include "SimplestHot.hpp"
#include "SimplestPanel.hpp"
#endif
#if defined(AEHL_SKELETON_BRIDGE) || defined(AEHL_SIMPLEST_BRIDGE)
#define AEHL_PARAMETER_BRIDGE 1
#endif
#if defined(AEHL_SIMPLEST) && (defined(AEHL_SKELETON) || defined(AEHL_SKELETON_BRIDGE) || defined(AEHL_MARKER_BRIDGE))
#error Simplest requires an exclusive reference profile
#endif
#if defined(AEHL_SKELETON) || defined(AEHL_SIMPLEST)
#define AEHL_SAMPLE_REFERENCE 1
#endif
#ifdef AEHL_PARAMETER_BRIDGE
#include "GainSnapshot.hpp"
#endif
#ifdef AEHL_SIMPLEST_BRIDGE
#include "../marker_bridge/SimplestRenderDiagnostic.hpp"
#endif
#include "ImageProvenance.hpp"
#include "RecordedMatch.hpp"
#ifdef AEHL_TERMINAL_READER
#include "IndependentRelease.hpp"
#endif
#ifdef AEHL_LEASED_MATCH
#include "../module_lease/Lease.hpp"
#include "../module_lease/Metadata.hpp"
#endif
#ifdef AEHL_SNAPSHOT_MATCH
#ifndef AEHL_LEASED_MATCH
#error Snapshot Match requires leased Match
#endif
#include "MatchSnapshotConfig.hpp"
#include "../match_snapshot/Context.hpp"
#include "../match_snapshot/Selection.hpp"
#endif
#include <memory>
#ifdef AEHL_CLASS_CATALOG
#include <map>
#endif
#ifdef AEHL_GUARDED_IDLE
#ifndef AEHL_TERMINAL_READER
#error Guarded Idle requires the prepared terminal reader profile
#endif
#include "IdleCompletion.hpp"
#endif
#include "CalibrationConfig.hpp" // Generated only by the offline builder.
#ifdef AEHL_GENERIC_SLOTSET
#include "GenericSlots.hpp"
namespace {
// Chosen before each discovery on the main thread. Candidate
// validation independently checks that the descriptor matches this class.
unsigned slotset_index = 0;
const generic_slots::Slot& ActiveSlot() { return generic_slots::slots[slotset_index]; }
constexpr auto slot_count = sizeof(generic_slots::slots) / sizeof(generic_slots::slots[0]);
#ifdef AEHL_CLASS_CATALOG
static_assert(slot_count == generic_effect::profile_count);
#else
static_assert(slot_count == 3);
#endif
}
#define calibration_marker_module (ActiveSlot().module)
#define calibration_marker_sha256 (ActiveSlot().sha256)
#define calibration_name (ActiveSlot().name)
#define calibration_match (ActiveSlot().match)
#endif
#ifdef AEHL_SCENE_PAIR
namespace {
// The slot is immutable throughout each poll sequence. The AE main thread
// advances from the first verified, saved project to a fresh one only once.
unsigned pair_scene = 0;
const char* PairName() { return pair_scene == 1 ? "retime" : "glow"; }
std::string SceneControl() { return std::string(calibration_control) + "/" + PairName(); }
}
#ifdef AEHL_NATIVE_MOTION
#define calibration_guest_module (pair_scene == 2 ? calibration_second_module : calibration_guest_module)
#define calibration_guest_match (pair_scene == 2 ? calibration_second_match : calibration_guest_match)
#define calibration_guest_version (pair_scene == 2 ? calibration_second_version : calibration_guest_version)
#define calibration_guest_sha256 (pair_scene == 2 ? calibration_second_sha256 : calibration_guest_sha256)
#define calibration_guest_entry (pair_scene == 2 ? calibration_second_entry : calibration_guest_entry)
#define calibration_guest_uuid (pair_scene == 2 ? calibration_second_uuid : calibration_guest_uuid)
#endif
#endif
#if defined(AEHL_RESOURCE_ONLY_MARKER) && !defined(AEHL_REGISTRATION_ROUTE_RESOURCE_MATCH)
#error Resource-only observer requires an explicit read-only resource discriminator
#endif
#include "../ordinary_discovery/ResourcePassJournal.hpp"
#include "../ordinary_discovery/ResidentImageBinding.hpp"
#include <chrono>
#include <cstdint>
#include <climits>
#include <cstring>
#include <cstdlib>
#include <dlfcn.h>
#include <filesystem>
#include <libproc.h>
#include <mach-o/dyld.h>
#include <mach/mach_time.h>
#include <pthread.h>
#include <sstream>

extern "C" __attribute__((visibility("default")))
const char* AEHL_CalibrationBuildIdentity() noexcept { return calibration_build; }

#ifdef AEHL_TRACE_IDENTITY
extern "C" __attribute__((visibility("default"), noinline))
void AEHL_TraceReaderBoundary(unsigned stage, AEGP_InstalledEffectKey key,
    std::uintptr_t function, unsigned status, unsigned main_thread) noexcept {
    asm volatile("" : : "r"(stage), "r"(key), "r"(function), "r"(status), "r"(main_thread) : "memory");
}
#endif

namespace {
namespace io = resource_pass::journal_detail;
SPBasicSuite* basic = nullptr;
AEGP_PluginID plugin_id = 0;
startup_calibration::Once once;
bool consumed = false;
#ifdef AEHL_REQUIRE_ABSENCE
std::unique_ptr<generic_effect::Absence> exclusion;
std::unique_ptr<io::Fd> excluded_destination;
#endif
bool idle_active = false;
bool cleanup_ok = true;
bool queue_control = false; // Explicit separate request; never an async fallback.
#ifdef AEHL_SIMPLEST_ABSENCE
constexpr bool registry_observation = true; // No request can select Apply or queue work in this binary.
#else
bool registry_observation = false; // Read-only; cannot fall through to Apply/frame.
#endif
bool match_call_active = false;
bool match_call_reentry = false;
#ifdef AEHL_GUARDED_IDLE
std::unique_ptr<idle_completion::Protocol> idle_protocol;
startup_terminal::Clock::time_point idle_completion_deadline,idle_scope_deadline,idle_return_deadline;
#endif
const char* diagnostic_stage = "authorization";
const char* diagnostic_suite = nullptr;
A_long diagnostic_suite_version = 0;
SPErr diagnostic_host_error = 0;
bool diagnostic_host_error_known = false;
resident_binding::Difference diagnostic_difference;
void DiagnosticStage(const char* stage) noexcept {
    diagnostic_stage = stage;
    diagnostic_difference = {};
    diagnostic_suite = nullptr; diagnostic_suite_version = 0;
    diagnostic_host_error_known = false;
}
std::string DiagnosticDetails() {
    std::string details;
    if (diagnostic_suite) details += std::string("suite=") + diagnostic_suite +
        "\nsuite_version=" + std::to_string(diagnostic_suite_version) + "\n";
    if (diagnostic_host_error_known) details += "host_error=" + std::to_string(diagnostic_host_error) + "\n";
    if (diagnostic_difference.known) details +=
        "mismatch_relative_offset=" + std::to_string(diagnostic_difference.relative_offset) +
        "\nmismatch_file_offset=" + std::to_string(diagnostic_difference.file_offset) +
        "\nmismatch_expected_word=" + std::to_string(diagnostic_difference.expected_word) +
        "\nmismatch_actual_word=" + std::to_string(diagnostic_difference.actual_word) + "\n";
    return details;
}
void Require(bool okay) { if (!okay) throw std::runtime_error("calibration refused"); }
#ifdef AEHL_CALIBRATION_DIAGNOSTIC_CLOCK_TEST
// Only the owned request-test compilation defines this flag, never the bundle.
struct DiagnosticClock { bool enabled=false; std::uint64_t wall_ms=0, monotonic_ms=0,
    absolute_ticks=0, continuous_ticks=0; } diagnostic_clock;
#endif
std::uint64_t Now() {
#ifdef AEHL_CALIBRATION_DIAGNOSTIC_CLOCK_TEST
    if (diagnostic_clock.enabled) return diagnostic_clock.wall_ms / 1000;
#endif
    return static_cast<std::uint64_t>(std::chrono::duration_cast<std::chrono::seconds>(
        std::chrono::system_clock::now().time_since_epoch()).count());
}
std::uint64_t MonotonicMillis() {
#ifdef AEHL_CALIBRATION_DIAGNOSTIC_CLOCK_TEST
    if (diagnostic_clock.enabled) return diagnostic_clock.monotonic_ms;
#endif
    return static_cast<std::uint64_t>(std::chrono::duration_cast<std::chrono::milliseconds>(
        std::chrono::steady_clock::now().time_since_epoch()).count());
}
std::string Hex(const std::string& text) {
    constexpr char digits[] = "0123456789abcdef";
    std::string result; result.reserve(text.size() * 2);
    for (unsigned char c : text) { result.push_back(digits[c >> 4]); result.push_back(digits[c & 15]); }
    return result;
}
std::uint64_t Birth() {
    proc_bsdinfo info{};
    Require(proc_pidinfo(getpid(), PROC_PIDTBSDINFO, 0, &info, sizeof(info)) == sizeof(info));
    return info.pbi_start_tvsec * 1000000ULL + info.pbi_start_tvusec;
}
std::string Executable() {
    char value[PATH_MAX]; std::uint32_t size = sizeof(value);
    Require(_NSGetExecutablePath(value, &size) == 0);
    return std::filesystem::canonical(value).string();
}
std::string Module() {
    Dl_info info{};
    Require(dladdr(reinterpret_cast<void*>(&AEHL_CalibrationBuildIdentity), &info) && info.dli_fname);
    return std::filesystem::canonical(info.dli_fname).string();
}
io::Fd Directory() {
    auto dir = io::Directory(calibration_control);
    const auto st = io::Stat(dir.get());
    Require(st.st_uid == geteuid() && (st.st_mode & 07777) == 0700);
    return dir;
}
#ifdef AEHL_SCENE_PAIR
io::Fd SceneDirectory(const char* name = "") {
#ifdef AEHL_REQUIRE_ABSENCE
    if (!std::strcmp(name, "absence-request") || !std::strcmp(name, "absence-proof")) return Directory();
#endif
    if (pair_scene && std::strcmp(name, "request") && std::strcmp(name, "consumed") &&
        std::strcmp(name, "pair-transition") && std::strncmp(name, "request-", 8)) {
        auto root = Directory();
        io::Fd child(openat(root.get(), PairName(), O_DIRECTORY | O_RDONLY | O_NOFOLLOW | O_CLOEXEC));
        const auto st = io::Stat(child.get());
        Require(st.st_uid == geteuid() && (st.st_mode & 07777) == 0700);
        return child;
    }
    return Directory();
}
#endif
bool Exists(const char* name) {
#ifdef AEHL_SCENE_PAIR
    auto dir = SceneDirectory(name); struct stat st{};
#else
    auto dir = Directory(); struct stat st{};
#endif
    if (fstatat(dir.get(), name, &st, AT_SYMLINK_NOFOLLOW) == 0) return true;
    Require(errno == ENOENT); return false;
}
void Save(const char* name, const std::string& text) {
#ifdef AEHL_SCENE_PAIR
    auto dir = SceneDirectory(name);
#else
    auto dir = Directory();
#endif
    io::Fd fd(openat(dir.get(), name, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, 0600));
    Require(fd.get() >= 0 && fchmod(fd.get(), 0600) == 0);
    for (std::size_t offset = 0; offset < text.size();) {
        const auto n = write(fd.get(), text.data() + offset, text.size() - offset);
        if (n < 0 && errno == EINTR) continue;
        Require(n > 0); offset += static_cast<std::size_t>(n);
    }
    Require(fsync(fd.get()) == 0 && fd.close_checked() && fsync(dir.get()) == 0);
}
// Fixed one-shot timing metadata only. Missing/failed diagnostics remain UNKNOWN
// and cannot relax authorization, retry, mutate a project or skip cleanup.
void RequestTiming(unsigned phase, std::uint64_t deadline=0) noexcept {
    static constexpr const char* leaves[]={"request-received", "request-parsed",
        "request-deadline-check", "request-binding-before", "request-binding-after"};
    if (phase >= sizeof(leaves)/sizeof(leaves[0])) return;
    try {
        auto wall=static_cast<std::uint64_t>(std::chrono::duration_cast<std::chrono::milliseconds>(
            std::chrono::system_clock::now().time_since_epoch()).count());
        const auto monotonic=MonotonicMillis();
        auto absolute=mach_absolute_time(), continuous=mach_continuous_time();
        mach_timebase_info_data_t scale{};
        Require(mach_timebase_info(&scale)==KERN_SUCCESS && scale.numer && scale.denom);
#ifdef AEHL_CALIBRATION_DIAGNOSTIC_CLOCK_TEST
        if (diagnostic_clock.enabled) {
            wall=diagnostic_clock.wall_ms; absolute=diagnostic_clock.absolute_ticks;
            continuous=diagnostic_clock.continuous_ticks; scale.numer=scale.denom=1;
        }
#endif
        Save(leaves[phase], std::string("AEHL-CAL-TIMING-1\nbuild=")+calibration_build+
            "\npid="+std::to_string(getpid())+"\nbirth="+std::to_string(Birth())+
            "\nphase="+std::to_string(phase)+"\ndeadline="+std::to_string(deadline)+
            "\nwall_ms="+std::to_string(wall)+"\nmonotonic_ms="+std::to_string(monotonic)+
            "\nabsolute_ticks="+std::to_string(absolute)+"\ncontinuous_ticks="+std::to_string(continuous)+
            "\ntimebase_numer="+std::to_string(scale.numer)+"\ntimebase_denom="+std::to_string(scale.denom)+"\n");
    } catch (...) { /* No diagnostic write can change the operation's result. */ }
}
// Optional fixed metadata. Failure cannot change the SDK operation's result.
void DescribeProvider(const char* leaf, std::uintptr_t address) noexcept {
    try {
        const auto image = startup_image::Inspect(address, [](std::uintptr_t pointer, startup_image::Facts& facts) {
            Dl_info info{};
            if (!dladdr(reinterpret_cast<void*>(pointer), &info)) return false;
            facts.path = info.dli_fname;
            facts.base = reinterpret_cast<std::uintptr_t>(info.dli_fbase);
            return true;
        });
        Save(leaf, std::string("AEHL-CAL-PROVIDER-1\nbuild=") + calibration_build +
            "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
            "\nstatus=" + (image.known ? "IMAGE_DESCRIBED" : "UNKNOWN") +
            "\naddress=" + std::to_string(address) + "\nbase=" + std::to_string(image.base) +
            "\noffset=" + std::to_string(image.offset) + "\npath_hex=" + image.path_hex +
            "\nownership=NOT_ACQUIRED\n");
    } catch (...) {}
}
// Fixed own startup facts only; diagnostics cannot change registration outcome.
void StartupStage(unsigned stage) noexcept {
    static constexpr const char* leaves[] = {
        "startup-entry", "startup-acquire-before", "startup-acquire-after",
        "startup-register-before", "startup-register-after", "startup-release-after",
        "startup-ready-before", "startup-ready-after"};
    if (stage >= sizeof(leaves) / sizeof(leaves[0])) return;
    try {
        const auto wall = std::chrono::duration_cast<std::chrono::milliseconds>(
            std::chrono::system_clock::now().time_since_epoch()).count();
        Save(leaves[stage], std::string("AEHL-CAL-STARTUP-STAGE-1\nbuild=") + calibration_build +
            "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
            "\nstage=" + std::to_string(stage) + "\nwall_ms=" + std::to_string(wall) +
            "\nmonotonic_ms=" + std::to_string(MonotonicMillis()) + "\n");
    } catch (...) { /* A missing stage remains unknown, never acceptance. */ }
}
std::string Read(const char* name, off_t limit = 512) {
#ifdef AEHL_SCENE_PAIR
    auto dir = SceneDirectory(name);
#else
    auto dir = Directory();
#endif
    io::Fd fd(openat(dir.get(), name, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC));
    Require(fd.get() >= 0); const auto before = io::Stat(fd.get());
    Require(S_ISREG(before.st_mode) && before.st_uid == geteuid() && before.st_nlink == 1 &&
            (before.st_mode & 07777) == 0600 && before.st_size > 0 && before.st_size <= limit);
    std::string text(static_cast<std::size_t>(before.st_size), '\0');
    for (std::size_t offset = 0; offset < text.size();) {
        const auto n = read(fd.get(), text.data() + offset, text.size() - offset);
        if (n < 0 && errno == EINTR) continue;
        Require(n > 0); offset += static_cast<std::size_t>(n);
    }
    char extra;
    Require(read(fd.get(), &extra, 1) == 0 && io::Same(before, io::Stat(fd.get())));
    return text;
}
#ifdef AEHL_REQUIRE_ABSENCE
void ExclusionDirectory(bool empty) {
    const auto path = std::filesystem::path(calibration_control).parent_path()
#ifdef AEHL_SCENE_PAIR
        / "glow"
#endif
        / "private";
    if (!excluded_destination)
        excluded_destination = std::make_unique<io::Fd>(io::Directory(path.string()));
    const auto held = io::Stat(excluded_destination->get());
    const auto current = io::Directory(path.string());
    const auto named = io::Stat(current.get());
    Require(held.st_dev == named.st_dev && held.st_ino == named.st_ino &&
            held.st_uid == geteuid() && (held.st_mode & 07777) == 0700);
    if (empty) Require(std::filesystem::is_empty(path) && io::Same(held, io::Stat(excluded_destination->get())));
}
void CheckExclusion() {
    Require(exclusion && !exclusion->proof.empty() && Now() < exclusion->deadline &&
            generic_effect::Absence::Clock::now() < exclusion->stop &&
            Read("absence-request", 2048) == exclusion->request && Read("absence-proof", 2048) == exclusion->proof);
    ExclusionDirectory(false);
}
#endif
template<class T> class Suite {
    const char* name_; A_long version_;
public:
    const T* value = nullptr;
    Suite(const char* name, A_long version) : name_(name), version_(version) {
        DiagnosticStage("sdk-suite-acquire");
        diagnostic_suite = name_; diagnostic_suite_version = version_;
        Require(basic && basic->AcquireSuite && basic->ReleaseSuite);
        const auto error = basic->AcquireSuite(name_, version_, reinterpret_cast<const void**>(&value));
        diagnostic_host_error = error; diagnostic_host_error_known = true;
        if (error || !value) {
            diagnostic_stage = error ? "sdk-suite-acquire" : "sdk-suite-empty";
            if (value) cleanup_ok = false; // No ownership contract for a failed acquisition.
            value = nullptr; throw std::runtime_error("suite unavailable");
        }
    }
    ~Suite() { if (value && basic->ReleaseSuite(name_, version_)) cleanup_ok = false; }
    Suite(const Suite&) = delete; Suite& operator=(const Suite&) = delete;
};

#ifdef AEHL_LEASED_MATCH
class ProviderScope {
    std::unique_ptr<module_lease::Lease> lease_;
    module_lease::Metadata metadata_;
    std::uintptr_t base_ = 0;
    std::string prefix_;
public:
    static constexpr const char* path = "/Applications/Adobe After Effects 2025/Adobe After Effects 2025.app/Contents/Required/AEGPDriver.plugin/Contents/MacOS/AEGPDriver";
    ProviderScope() {
        if (!registry_observation) return;
        Require(pthread_main_np() == 1 && !match_call_active);
        lease_ = std::make_unique<module_lease::Lease>(path);
        const auto symbol = lease_->Symbol("GPMain_AEGPDriver"); // Attribution only, never invoked.
        Dl_info info{};
        Require(dladdr(symbol,&info) && info.dli_fbase && info.dli_fname &&
                std::strcmp(info.dli_fname,path) == 0);
        base_ = reinterpret_cast<std::uintptr_t>(info.dli_fbase);
        const auto address = reinterpret_cast<std::uintptr_t>(symbol);
        Require(address >= base_ && address-base_ == 0x7fcc);
        const auto bytes = module_lease::CopyPinnedHeader(base_);
        metadata_ = module_lease::Parse(bytes.data(),bytes.size(),base_);
        const auto uuid = Hex(std::string(reinterpret_cast<const char*>(metadata_.uuid.data()),16));
        Require(uuid == "a1e61d1111e031e580fc1a594c5d1f31" && metadata_.executable.size() == 1 &&
                metadata_.executable[0].begin == base_ && metadata_.executable[0].end-base_ == 737280);
        prefix_ = std::string("AEHL-CAL-LEASE-1\nbuild=") + calibration_build +
            "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
            "\nbase=" + std::to_string(base_) + "\nuuid_hex=" + uuid +
            "\npath_hex=" + Hex(path) + "\n";
        Save("lease-begin",prefix_ + "phase=ACQUIRED\nanchor=" + std::to_string(address) +
            "\nflags=NOLOAD_LAZY_LOCAL_FIRST\nheader_extent=4920\nexec_begin=" + std::to_string(base_) +
            "\nexec_end=" + std::to_string(base_+737280) + "\nmonotonic_ms=" + std::to_string(MonotonicMillis()) + "\n");
    }
    void Validate(std::uintptr_t function) const {
        Require(lease_ != nullptr && module_lease::Contains(metadata_,function));
        Dl_info info{};
        Require(dladdr(reinterpret_cast<const void*>(function),&info) && info.dli_fbase && info.dli_fname &&
                reinterpret_cast<std::uintptr_t>(info.dli_fbase) == base_ && std::strcmp(info.dli_fname,path) == 0);
    }
    ~ProviderScope() {
        if (!lease_) return;
        try {
            const auto status = lease_->Close(); // Members declared after this scope released their suites first.
            if (status) cleanup_ok=false;
            Save("lease-end",prefix_ + "phase=RELEASED\nclose_error=" + std::to_string(status) +
                "\nmonotonic_ms=" + std::to_string(MonotonicMillis()) + "\n");
        } catch (...) { cleanup_ok=false; }
    }
};
#endif

// Read-only scripting is only a safety check. It is not registry evidence.
#ifdef AEHL_SNAPSHOT_MATCH
class SnapshotScope {
    std::string prefix_;
    match_snapshot::Episode episode_;
    match_snapshot::Observation before_;
    std::uintptr_t function_;
public:
    SnapshotScope(const std::string& prefix, std::uintptr_t function, std::function<bool()> allowed):
        prefix_(match_snapshot::ContextFields(prefix)), episode_(match_snapshot::pinned::images,std::move(allowed)), function_(function) {
        prefix_ += "manifest=" + std::string(match_snapshot::pinned::digest) +
            "\naddress=" + std::to_string(function_) +
            "\nbase0=" + std::to_string(episode_.Base(0)) + "\nbase1=" + std::to_string(episode_.Base(1)) +
            "\nclaim=UNSYNCHRONIZED_DIAGNOSTIC_SAMPLE\n";
        Save("snapshot-open", "AEHL-CAL-SNAPSHOT-1\n" + prefix_ + "phase=ACQUIRED\n");
    }
    void Before() {
        try {
        before_=episode_.Capture(match_snapshot::pinned::ranges,37,function_);
        Save("snapshot-pre", "AEHL-CAL-SNAPSHOT-1\n"+prefix_+"phase=PRE\nmonotonic_ms="+
            std::to_string(MonotonicMillis())+"\n"+before_.rows);
        } catch (const match_snapshot::Refusal& refusal) {
            Save("snapshot-refusal", "AEHL-CAL-SNAPSHOT-REFUSAL-1\n"+prefix_+
                "phase=PRE\nrange="+std::to_string(episode_.ActiveRange())+
                "\nreason_hex="+Hex(refusal.reason)+"\nsample_hex="+episode_.LastSampleHex()+"\n");
            throw;
        }
    }
    void After() {
        try {
        const auto after=episode_.Capture(match_snapshot::pinned::ranges,37,function_);
        Save("snapshot-post", "AEHL-CAL-SNAPSHOT-1\n"+prefix_+"phase=POST\nmonotonic_ms="+
            std::to_string(MonotonicMillis())+"\n"+after.rows);
        Require(before_.bytes==after.bytes && before_.rows==after.rows);
        } catch (const match_snapshot::Refusal& refusal) {
            Save("snapshot-refusal", "AEHL-CAL-SNAPSHOT-REFUSAL-1\n"+prefix_+
                "phase=POST\nrange="+std::to_string(episode_.ActiveRange())+
                "\nreason_hex="+Hex(refusal.reason)+"\nsample_hex="+episode_.LastSampleHex()+"\n");
            throw;
        }
    }
    ~SnapshotScope() {
        try {
            const bool okay=episode_.Close(); if (!okay) cleanup_ok=false;
            Save("snapshot-close", "AEHL-CAL-SNAPSHOT-1\n"+prefix_+"phase=RELEASED\nclose_ok="+
                (okay ? std::string("YES") : std::string("NO"))+"\n");
        } catch (...) { cleanup_ok=false; }
    }
};
#endif
constexpr const char* blank_script = R"JS((function () {
    var p = app.project;
    if (!/^25\.6(?:\.0)?x101$/.test(app.version) || app.buildNumber !== 101) return 'REFUSED:host-version';
    if (!p || p.file !== null) return 'REFUSED:unsaved-project';
    if (p.dirty !== false || p.numItems !== 0) return 'REFUSED:blank-project';
    if (p.renderQueue.numItems !== 0 || p.renderQueue.rendering !== false) return 'REFUSED:render-queue';
    if (typeof p.workingSpace !== 'string' || typeof p.linearBlending !== 'boolean' ||
        typeof p.linearizeWorkingSpace !== 'boolean') return 'REFUSED:color-route';
    if (typeof p.revision !== 'number' || p.revision < 1 || Math.floor(p.revision) !== p.revision)
        return 'REFUSED:revision';
    return 'AEHL-CAL-BLANK-1\n' + p.revision + '\n';
})())JS";

#if defined(AEHL_MARKER_BRIDGE) || (defined(AEHL_SAMPLE_REFERENCE) && !defined(AEHL_GENERIC_RUNTIME))
#ifndef AEHL_REFERENCE_QUEUE
#error Bridge requires the isolated reference queue
#endif
resident_binding::Digest Digest(const std::string& binary);

// Compare stable dyld inventories without loading the guest. An error resolving
// an image is never interpreted as absence. Refuse same-name copies elsewhere.
void CheckGuestImage(bool connected) {
    const auto before = resident_binding::Snapshot();
    const auto stem = std::filesystem::path(calibration_guest_module).filename();
    unsigned matches = 0;
    for (const auto& image : before) {
#if defined(AEHL_CHECK_EMPTY_DESTINATION) || defined(AEHL_SIMPLEST_PROJECT)
        if (!connected || image.path != calibration_guest_module) simplest_absence::CheckUUID(image.header);
#endif
        if (std::filesystem::path(image.path).filename() != stem) continue;
        Require(image.path == calibration_guest_module);
        ++matches;
    }
    Require(matches == (connected ? 1u : 0u) && before == resident_binding::Snapshot());
    if (connected) {
        resident_binding::Resolve({calibration_guest_module, Digest(calibration_guest_sha256)},
#ifdef AEHL_SAMPLE_REFERENCE
                                  {"_EffectMain", "_PluginDataEntryFunction2"});
#else
                                  {"_EffectMain", "_AEHL_MarkerBuildIdentity", "_AEHL_MarkerStartupState"});
#endif
    }
}

#endif
#ifdef AEHL_MARKER_BRIDGE
constexpr auto effect_build = calibration_guest_build;
void CheckGuestState(const resident_binding::BoundImage& bridge, bool connected, std::ostream& log) {
    startup_marker::StartupState state;
    const auto read = reinterpret_cast<startup_marker::ReadStartupState>(const_cast<void*>(
        bridge.functions.at("_AEHL_BridgeState")));
    Require(read(&state) == connected);
    CheckGuestImage(connected);
    if (!connected) return;
    Require(state.magic == 0x41454853 && state.version == 4 && !state.reserved && !state.reserved2 &&
            !state.registration_started && !state.registration_completed && !state.last_callback_result &&
            !state.registration_on_main && !state.callback_address && !state.context_ready &&
#ifdef AEHL_PIPL_BRIDGE
            startup_marker::ResourceOnlyWitness(state) &&
#else
            state.metadata_entry_present == 1 &&
#endif
            state.global_setup_calls == 1 &&
            state.parameter_setup_calls == 1 && std::strncmp(state.registration_match,
                calibration_guest_match, sizeof(state.registration_match)) == 0);
    log << "registration_started=" << state.registration_started
        << "\nregistration_completed=" << state.registration_completed
        << "\ncallback_address=" << state.callback_address << "\ncontext_ready=" << state.context_ready
        << "\nmetadata_entry_present=" << state.metadata_entry_present
        << "\nglobal_setup_calls=" << state.global_setup_calls
        << "\nparameter_setup_calls=" << state.parameter_setup_calls << '\n';
}
#else
constexpr auto effect_build = calibration_build;
#endif

#ifdef AEHL_PARAMETER_BRIDGE
// Counter belongs to our signed bridge. The native guest has no diagnostic ABI.
std::uint64_t SampleCounter(bool connected) {
    const auto bridge = resident_binding::Resolve({calibration_marker_module, Digest(calibration_marker_sha256)},
        {"_AEHL_BridgeCounter", "_AEHL_MarkerBuildIdentity"});
    using Counter = std::uint64_t (*)() noexcept;
    using Build = const char* (*)() noexcept;
    Require(std::strcmp(reinterpret_cast<Build>(const_cast<void*>(
        bridge.functions.at("_AEHL_MarkerBuildIdentity")))(), calibration_build) == 0);
    const auto count = reinterpret_cast<Counter>(const_cast<void*>(bridge.functions.at("_AEHL_BridgeCounter")))();
    Require((count != UINT64_MAX) == connected);
    return count;
}

#ifdef AEHL_SIMPLEST_BRIDGE
// Only the observer writes files, never the render thread. This captures the
// most recently finished callback, which may belong to an earlier job if AE
// did not call the bridge. The independent counter remains authoritative.
struct RenderObservation {
    const std::string& state;
    std::int32_t key;
    ~RenderObservation() noexcept {
        try {
            const auto bridge = resident_binding::Resolve(
                {calibration_marker_module, Digest(calibration_marker_sha256)}, {"_AEHL_SimplestRenderDiagnostic"});
            using Read = bool (*)(SimplestRenderDiagnostic*) noexcept;
            const auto read = reinterpret_cast<Read>(const_cast<void*>(
                bridge.functions.at("_AEHL_SimplestRenderDiagnostic")));
            constexpr const char* stages[] = {
                "NotCalled", "Busy", "Disconnected", "OutData", "InData", "Iterate", "AppId", "ParamCount",
                "Params", "Output", "InputType", "SliderType", "Origin", "Extent", "Opacity",
                "InputWorld", "OutputWorld", "Overlap", "Services", "InputFormat", "OutputFormat",
                "NewWorld", "ScratchWorld", "ScratchOverlap", "ScratchFormat", "Guest", "Dispose",
                "Release", "Exception", "Published"
            };
            static_assert(std::size(stages) == static_cast<unsigned>(SimplestStage::Published) + 1);
            constexpr SimplestRenderDiagnostic expected{};
            SimplestRenderDiagnostic d{};
            if (!read(&d) || d.magic != expected.magic || d.version != expected.version || d.size != sizeof(d) ||
                static_cast<unsigned>(d.stage) >= std::size(stages)) return;
            std::ostringstream log;
            log << "AEHL-SIMPLEST-RENDER-1\nbuild=" << calibration_build << "\nkey=" << key
                << "\nstate=" << state << "\nstage=" << stages[static_cast<unsigned>(d.stage)]
                << "\nerror=" << d.error << "\ndetail=" << d.detail
                << "\ncalls=" << d.calls << "\ncompleted=" << d.completed
                << "\nparams=" << d.params << "\ninput_type=" << d.input_type << "\nslider_type=" << d.slider_type
                << "\ninput_flags=" << d.input_flags << "\noutput_flags=" << d.output_flags
                << "\nscratch_flags=" << d.scratch_flags << "\nleft=" << d.left << "\ntop=" << d.top
                << "\nright=" << d.right << "\nbottom=" << d.bottom << '\n';
            Save(("diagnostic-" + state).c_str(), log.str());
        } catch (...) {} // Optional. Never mask a queue failure or relax the cleanup proof.
    }
};
#endif

// Both profiles use the same save/open protocol and independent receipts.
struct ProjectProfile {
    const char *file, *refusal, *refusal_header, *objects, *objects_header, *reopen, *reopen_header, *controls;
};
#ifdef AEHL_SIMPLEST_BRIDGE
constexpr ProjectProfile profile{
    "Simplest.aep", "simplest-refusal", "AEHL-SIMPLEST-REFUSAL-1", "simplest-objects",
    "AEHL-SIMPLEST-OBJECTS-1", "simplest-reopen", "AEHL-SIMPLEST-REOPEN-1", "opacity=60\nscene=SHIFT16"};
#else
constexpr ProjectProfile profile{
    "Gain.aep", "gain-refusal", "AEHL-GAIN-REFUSAL-1", "gain-objects",
    "AEHL-GAIN-OBJECTS-1", "gain-reopen", "AEHL-GAIN-REOPEN-1", "gain=60"};
#endif

#endif
#if defined(AEHL_PARAMETER_BRIDGE) || defined(AEHL_RSMB_MOTION)
// Bound the saved project to a private, ordinary single-link file. Keep the
// original descriptor through reopen, and verify identity and bytes on both sides.
struct SavedProject {
#ifdef AEHL_GENERIC_PROJECT
    static constexpr auto name = "Project.aep";
#elif defined(AEHL_RSMB_MOTION)
    static constexpr auto name = "Motion.aep";
#elif defined(AEHL_SIMPLEST_PROJECT)
    const char* const name;
    explicit SavedProject(const char* file_name = "Project.aep") : name(file_name) {}
#else
    static constexpr auto name = profile.file;
#endif
#ifdef AEHL_SCENE_PAIR
    io::Fd directory = SceneDirectory();
#else
    io::Fd directory = Directory();
#endif
    io::Fd file{openat(directory.get(), name, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC)};
    struct stat identity = io::Stat(file.get());
    std::string Hash() const {
        Require(S_ISREG(identity.st_mode) && identity.st_uid == geteuid() && identity.st_nlink == 1 &&
                identity.st_size > 0 && identity.st_size <= 8 * 1024 * 1024);
        struct stat named{};
#ifdef AEHL_SCENE_PAIR
        auto dir = SceneDirectory();
#else
        auto dir = Directory();
#endif
        Require(fstatat(dir.get(), name, &named, AT_SYMLINK_NOFOLLOW) == 0 && io::Same(identity, named));
        resident_binding::Bytes bytes(static_cast<std::size_t>(identity.st_size));
        Require(pread(file.get(), bytes.data(), bytes.size(), 0) == identity.st_size &&
                io::Same(identity, io::Stat(file.get())));
        const auto hash = resident_binding::Hash(bytes);
        return Hex(std::string(hash.begin(), hash.end()));
    }
};
#endif

#if defined(AEHL_SCENE_PAIR) || defined(AEHL_REQUIRE_ABSENCE)
constexpr std::uint64_t request_limit = 600;
#elif defined(AEHL_GENERIC_RUNTIME)
constexpr std::uint64_t request_limit = generic_auto ? 120 : 600;
#elif defined(AEHL_SIMPLEST_PROJECT)
constexpr std::uint64_t request_limit = 600;
#else
constexpr std::uint64_t request_limit = 120;
#endif
#if defined(AEHL_RSMB_MOTION) || defined(AEHL_GENERIC_RUNTIME)
resident_binding::Digest Digest(const std::string& binary);
#endif
class Backend {
    static std::chrono::seconds Budget(std::uint64_t deadline) {
        const auto now=::Now(); return std::chrono::seconds(deadline>now ?
            std::min<std::uint64_t>(deadline-now,request_limit) : 0);
    }
    const std::uint64_t deadline_;
    const std::chrono::steady_clock::time_point monotonic_stop_;
#ifdef AEHL_CHECK_EMPTY_DESTINATION
    const simplest_absence::Target destination_{calibration_control, calibration_guest_module};
#ifdef AEHL_SIMPLEST_HOT
    std::unique_ptr<simplest_hot::Selection> selection_;
    std::int64_t hot_revision_ = 0;
    std::string hot_request_, hot_installed_;
#endif
#endif
#ifdef AEHL_LEASED_MATCH
    ProviderScope provider_scope_; // Destroyed after all acquired suites below.
#endif
#ifdef AEHL_SNAPSHOT_MATCH
    std::unique_ptr<SnapshotScope> snapshot_scope_; // Destroyed after suites; before provider_scope_.
#endif
    Suite<AEGP_EffectSuite5> effect_{kAEGPEffectSuite, kAEGPEffectSuiteVersion5};
    Suite<AEGP_CompSuite12> comp_{kAEGPCompSuite, kAEGPCompSuiteVersion12};
    Suite<AEGP_UtilitySuite6> utility_{kAEGPUtilitySuite, kAEGPUtilitySuiteVersion6};
    Suite<AEGP_MemorySuite1> memory_{kAEGPMemorySuite, kAEGPMemorySuiteVersion1};
    Suite<AEGP_ProjSuite6> project_suite_{kAEGPProjSuite, kAEGPProjSuiteVersion6};
    Suite<AEGP_ColorSettingsSuite6> color_suite_{kAEGPColorSettingsSuite, kAEGPColorSettingsSuiteVersion6};
    AEGP_ProjectH project_ = nullptr;
    AEGP_ItemH root_ = nullptr;
    AEGP_CompH fixture_ = nullptr;
    AEGP_LayerH layer_ = nullptr;
    AEGP_EffectRefH reference_ = nullptr;
    std::string saved_project_; // Empty for all unsaved-project profiles.
    std::string queue_snapshot_; // Exact post-render revision; user edits revoke shutdown proof.
    bool match_receipt_consumed_ = false; // One separately identified capture; legacy profiles retain first lookup.
#ifdef AEHL_SNAPSHOT_MATCH
    match_snapshot::Selection selection_;
    const std::uint64_t suite_acquisition_id_=MonotonicMillis();
#endif
    bool SameProject() {
        if (pthread_main_np() != 1) return false;
        A_long count = 0; AEGP_ProjectH current = nullptr;
        return project_suite_.value->AEGP_GetNumProjects(&count) == 0 && count == 1 &&
            project_suite_.value->AEGP_GetProjectByIndex(0, &current) == 0 && current == project_;
    }
    bool OperationAllowed() { return std::chrono::steady_clock::now() < monotonic_stop_ &&
        Now() < deadline_ && SameProject() && Now() < deadline_; }
    bool NonOCIO() {
        A_Boolean ocio=TRUE;
        if (!OperationAllowed()) return false;
        const auto error = color_suite_.value->AEGP_IsOCIOColorManagementUsed(plugin_id, &ocio);
#ifdef AEHL_SIMPLEST_PROJECT
        if (error) {
            DiagnosticStage("project-color-query");
            diagnostic_host_error = error;
            diagnostic_host_error_known = true;
        } else if (ocio != FALSE) DiagnosticStage("project-color-engine");
#endif
        return !error && ocio == FALSE && OperationAllowed();
    }
    void GuardProject() {
        const auto* p = project_suite_.value;
        A_long count = 0; AEGP_ProjectH current = nullptr; A_Boolean dirty = TRUE;
        AEGP_ProjBitDepth depth{};
        DiagnosticStage("native-project-count");
        const auto count_error = p->AEGP_GetNumProjects(&count);
        if (count_error) {
            diagnostic_host_error = count_error;
            diagnostic_host_error_known = true;
            Require(false);
        }
#ifdef AEHL_SIMPLEST_PROJECT
        if (count != 1) DiagnosticStage(count == 0 ? "native-project-empty" :
                                       count > 1 ? "native-project-multiple" : "native-project-invalid");
#endif
        Require(count == 1);
        diagnostic_stage="native-project-handle";
        Require(p->AEGP_GetProjectByIndex(0, &current) == 0 && current && (!project_ || current == project_));
        diagnostic_stage="native-project-clean";
        Require(p->AEGP_ProjectIsDirty(current, &dirty) == 0 && !dirty);
        diagnostic_stage="native-project-depth-valid";
        Require(p->AEGP_GetProjectBitDepth(current, &depth) == 0 &&
            (depth == AEGP_ProjBitDepth_8 || depth == AEGP_ProjBitDepth_16 || depth == AEGP_ProjBitDepth_32));
        project_ = current;
    }
public:
    explicit Backend(std::uint64_t deadline) : deadline_(deadline), monotonic_stop_(
        std::chrono::steady_clock::now()+Budget(deadline)) {
        DiagnosticStage("backend-function-table");
        const auto* e = effect_.value; const auto* m = memory_.value;
        Require(e->AEGP_GetNumInstalledEffects && e->AEGP_GetNextInstalledEffect &&
            e->AEGP_GetEffectMatchName && e->AEGP_GetEffectName && e->AEGP_ApplyEffect &&
            e->AEGP_GetInstalledKeyFromLayerEffect && e->AEGP_DisposeEffect && e->AEGP_EffectCallGeneric &&
            e->AEGP_GetLayerEffectByIndex && e->AEGP_GetLayerNumEffects &&
            comp_.value->AEGP_CreateComp && comp_.value->AEGP_CreateSolidInComp &&
            utility_.value->AEGP_ExecuteScript && utility_.value->AEGP_IsScriptingAvailable &&
            m->AEGP_GetMemHandleSize && m->AEGP_LockMemHandle && m->AEGP_UnlockMemHandle && m->AEGP_FreeMemHandle);
        const auto* p = project_suite_.value;
        DiagnosticStage("backend-project-table");
        Require(p->AEGP_GetNumProjects && p->AEGP_GetProjectByIndex && p->AEGP_ProjectIsDirty &&
            p->AEGP_GetProjectBitDepth && p->AEGP_SetProjectBitDepth && p->AEGP_GetProjectRootFolder);
        DiagnosticStage("backend-color-table");
        Require(color_suite_.value->AEGP_IsOCIOColorManagementUsed);
        std::ostringstream out;
        out << "AEHL-CAL-SUITE-1\nname=" << kAEGPEffectSuite << "\nversion=" << kAEGPEffectSuiteVersion5
            << "\ntable=" << reinterpret_cast<std::uintptr_t>(e)
            << "\ncount=" << reinterpret_cast<std::uintptr_t>(e->AEGP_GetNumInstalledEffects)
            << "\nnext=" << reinterpret_cast<std::uintptr_t>(e->AEGP_GetNextInstalledEffect)
            << "\nmatch=" << reinterpret_cast<std::uintptr_t>(e->AEGP_GetEffectMatchName)
            << "\nname_slot=" << reinterpret_cast<std::uintptr_t>(e->AEGP_GetEffectName)
            << "\napply=" << reinterpret_cast<std::uintptr_t>(e->AEGP_ApplyEffect)
            << "\nreverse=" << reinterpret_cast<std::uintptr_t>(e->AEGP_GetInstalledKeyFromLayerEffect) << '\n';
        DiagnosticStage("backend-suite-journal");
#if defined(AEHL_REQUIRE_ABSENCE) && !defined(AEHL_SCENE_PAIR) && !defined(AEHL_PICK_RENDER)
        // The probe and selection share one directory. Keep the suite
        // journals separate and write each exactly once.
        if (!exclusion) {
            Save("absence-suite", out.str());
            return;
        }
#endif
        Save("suite", out.str());
        DescribeProvider("provider-count", reinterpret_cast<std::uintptr_t>(e->AEGP_GetNumInstalledEffects));
        DescribeProvider("provider-next", reinterpret_cast<std::uintptr_t>(e->AEGP_GetNextInstalledEffect));
        DescribeProvider("provider-match", reinterpret_cast<std::uintptr_t>(e->AEGP_GetEffectMatchName));
        DescribeProvider("provider-name", reinterpret_cast<std::uintptr_t>(e->AEGP_GetEffectName));
        DescribeProvider("provider-apply", reinterpret_cast<std::uintptr_t>(e->AEGP_ApplyEffect));
        DescribeProvider("provider-reverse", reinterpret_cast<std::uintptr_t>(e->AEGP_GetInstalledKeyFromLayerEffect));
    }
    ~Backend() { if (reference_) { auto ref = reference_; reference_ = nullptr;
        if (effect_.value->AEGP_DisposeEffect(ref)) cleanup_ok = false; } }
    bool MainThread() { return pthread_main_np() == 1; }
    std::uint64_t Now() { return ::Now(); }
#ifdef AEHL_SCENE_PAIR
    bool Consume() {
        const auto identity = std::string(calibration_build) + "\n";
        if (pair_scene == 2) return Read("consumed") == identity;
        Require(pair_scene == 1);
        Save("consumed", identity);
        return true;
    }
#else
    bool Consume() { Save("consumed", std::string(calibration_build) + "\n"); return true; }
#endif
    std::string Target() { return calibration_match; }
    std::string Script(const std::string& program) {
        diagnostic_stage="scripting-available";
        A_Boolean available = FALSE;
        Require(utility_.value->AEGP_IsScriptingAvailable(&available) == 0 && available);
        struct Handles {
            const AEGP_MemorySuite1* memory; AEGP_MemHandle result = nullptr, error = nullptr;
            ~Handles() { if (result && memory->AEGP_FreeMemHandle(result)) cleanup_ok = false;
                if (error && memory->AEGP_FreeMemHandle(error)) cleanup_ok = false; }
        } handles{memory_.value};
        diagnostic_stage="script-execution";
        Require(utility_.value->AEGP_ExecuteScript(plugin_id, program.c_str(), FALSE,
            &handles.result, &handles.error) == 0 && handles.result);
        diagnostic_stage="script-result";
        AEGP_MemSize size = 0;
        Require(memory_.value->AEGP_GetMemHandleSize(handles.result, &size) == 0 && size > 0 && size <= 4096);
        void* ptr = nullptr; Require(memory_.value->AEGP_LockMemHandle(handles.result, &ptr) == 0 && ptr);
        std::string text;
        try { const auto length = strnlen(static_cast<const char*>(ptr), size);
            Require(length < size); text.assign(static_cast<const char*>(ptr), length);
        } catch (...) { if (memory_.value->AEGP_UnlockMemHandle(handles.result)) cleanup_ok = false; throw; }
        Require(memory_.value->AEGP_UnlockMemHandle(handles.result) == 0);
        return text;
    }
    std::int64_t BlankProjectRevision() {
        GuardProject();
        const auto text = Script(blank_script);
        diagnostic_stage="blank-script";
        for (const auto* reason : {"host-version", "unsaved-project", "blank-project", "render-queue", "color-route", "revision"})
            if (text == std::string("REFUSED:")+reason) diagnostic_stage=reason;
        const std::string prefix = "AEHL-CAL-BLANK-1\n";
        Require(text.rfind(prefix, 0) == 0 && text.back() == '\n');
        const auto number = text.substr(prefix.size(), text.size() - prefix.size() - 1);
        Require(!number.empty() && number.find_first_not_of("0123456789") == number.npos);
        const auto revision = std::stoll(number);
        GuardProject();
        return revision;
    }
    std::int32_t Count() { diagnostic_stage="enumeration-sdk-count"; A_long value = -1;
        Require(effect_.value->AEGP_GetNumInstalledEffects(&value) == 0); return value; }
#ifdef AEHL_REFERENCE_QUEUE
    bool ExplicitEnd(std::int32_t cursor, const char** status = nullptr) {
        diagnostic_stage = "enumeration-sdk-end";
        // Success with an untouched output must not look like an explicit NONE.
        AEGP_InstalledEffectKey tail = -1;
        const auto error = effect_.value->AEGP_GetNextInstalledEffect(cursor, &tail);
        const bool ended = !error && tail == AEGP_InstalledEffectKey_NONE;
        if (status) *status = error ? "SDK_ERROR" : ended ? "EXPLICIT_NONE" :
                              tail == -1 ? "SENTINEL_REMAINS" : "OTHER_KEY";
        return ended;
    }
#endif
    std::int32_t Next(std::int32_t cursor) { diagnostic_stage="enumeration-sdk-next"; AEGP_InstalledEffectKey value = 0;
        Require(effect_.value->AEGP_GetNextInstalledEffect(cursor, &value) == 0);

#ifdef AEHL_SNAPSHOT_MATCH
        if (registry_observation) selection_.Next(cursor,value,MonotonicMillis());
#else
        if (registry_observation && !match_receipt_consumed_) {
            Require(cursor == 0 && value != 0 && MainThread() && OperationAllowed());
            Save("lookup-key", std::string("AEHL-CAL-MATCH-KEY-1\nbuild=") + calibration_build +
                "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
                "\ntable=" + std::to_string(reinterpret_cast<std::uintptr_t>(effect_.value)) +
                "\ninput=0\nkey=" + std::to_string(value) + "\nerror=0\nmonotonic_ms=" +
                std::to_string(MonotonicMillis()) + "\n");
        }
#endif
        return value; }
    std::string Match(std::int32_t key) { diagnostic_stage="enumeration-sdk-match"; char text[AEGP_MAX_EFFECT_MATCH_NAME_SIZE];
        std::memset(text, 0xff, sizeof(text));
        A_Err match_error = 0;
        if (registry_observation && !match_receipt_consumed_
#ifdef AEHL_SNAPSHOT_MATCH
            && selection_.armed
#endif
        ) {
            Require(MainThread() && OperationAllowed() && !match_call_active);
            match_receipt_consumed_ = true; // Never repair an incomplete episode by retry.
            match_call_reentry = false;
#ifdef AEHL_SNAPSHOT_MATCH
            selection_.Consume(key);
            const auto episode = selection_.capture_episode;
#else
            const auto episode = MonotonicMillis();
#endif
#ifdef AEHL_GUARDED_IDLE
            std::uint64_t thread=0;Require(pthread_threadid_np(nullptr,&thread)==0 && thread);
#else
            const auto thread = reinterpret_cast<std::uintptr_t>(pthread_self());
#endif
            const auto prefix = std::string("AEHL-CAL-MATCH-CALL-1\nbuild=") + calibration_build +
                "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
                "\nepisode=" + std::to_string(episode) + "\ncall=1\nthread=" + std::to_string(thread) +
                "\nsuite=AEGP Effect Suite\nversion=5\nkey=" + std::to_string(key) +
                "\ntable=" + std::to_string(reinterpret_cast<std::uintptr_t>(effect_.value)) +

#ifdef AEHL_SNAPSHOT_MATCH
                "\nkey_origin=OwnMarker_Selected_Returned_Next\ncapacity=" + std::to_string(sizeof(text)) +
#else
                "\nkey_origin=NameProjection_Observe_returned_Next\ncapacity=" + std::to_string(sizeof(text)) +
#endif
                "\noutput=" + std::to_string(reinterpret_cast<std::uintptr_t>(text)) + "\n";
            match_call_active = true;
            struct MatchReset { ~MatchReset() { match_call_active = false; } } reset;
#ifdef AEHL_TERMINAL_READER
            startup_terminal::ReleasePipe release_pipe(startup_terminal::ReleaseDescriptorFromEnvironment());
            const auto release_pid=static_cast<std::uint64_t>(getpid()), release_birth=Birth();
            startup_terminal::Context terminal_context{episode,1,
                startup_terminal::Clock::now()+std::chrono::seconds(30),
                [&](const startup_terminal::Anchor* location,const startup_terminal::Anchor& anchor) {
                    Require(MainThread() && OperationAllowed() && !match_call_reentry);
                    std::string fields="anchor="+std::to_string(reinterpret_cast<std::uintptr_t>(location))+"\n";
                    for(std::size_t i=0;i<anchor.size();++i) fields+="word"+std::to_string(i)+"="+std::to_string(anchor[i])+"\n";
                    fields+="deadline_ns="+std::to_string(terminal_context.deadline.time_since_epoch().count())+
                        "\nanchor_sha256="+startup_terminal::AnchorDigest(anchor)+"\nrelease_protocol=AEHL-RELEASE-1_EOF\n";
                    Save("reader-ready",prefix+"phase=TERMINAL_READY\nmechanism=SIGSTOP_SW_PREPARED\n"+fields);
                },
                [this]() { return MainThread() && OperationAllowed() && !match_call_reentry; },
                startup_terminal::SignalStop,
                [&](const startup_terminal::Anchor& anchor,startup_terminal::Clock::time_point deadline) {
                    return release_pipe.Consume(startup_terminal::ReleaseFrame(calibration_token,
                        release_pid,release_birth,anchor,deadline),deadline);
                }};
            startup_terminal::Scope terminal_scope(terminal_context);
#endif
            match_error = startup_match::Once(effect_.value->AEGP_GetEffectMatchName, key, text,
                [&](auto function) {
                    Require(function != nullptr);
                    const auto bytes = std::string(reinterpret_cast<const char*>(&function), sizeof(function));
                    std::string attribution = "attribution=UNKNOWN_PAC\n";
#if !__has_feature(ptrauth_calls)
                    const auto address = reinterpret_cast<std::uintptr_t>(function);
#ifdef AEHL_LEASED_MATCH
                    provider_scope_.Validate(address);
#endif
                    DescribeProvider("lookup-provider", address);
                    attribution = "address=" + std::to_string(address) + "\nattribution=DLADDR_METADATA_ONLY\n";
#endif
                    Save("lookup-begin", prefix + "phase=CALL_INTENT\nfunction_hex=" + Hex(bytes) +
                        "\n" + attribution +
#ifdef AEHL_LEASED_MATCH
                        "loaded_uuid=a1e61d1111e031e580fc1a594c5d1f31\nmapping_continuity=MODULE_LEASE_NORMAL_LOADER\nmonotonic_ms=" +
#else
                        "loaded_uuid=UNKNOWN\nmapping_continuity=UNKNOWN\nmonotonic_ms=" +
#endif
                        std::to_string(MonotonicMillis()) + "\n");
#ifdef AEHL_SNAPSHOT_MATCH
#if __has_feature(ptrauth_calls)
#error Snapshot Match supports only the pinned native arm64 pointer representation
#endif
                    diagnostic_stage="snapshot-pre";
                    snapshot_scope_=std::make_unique<SnapshotScope>(prefix,address,[this]() {
                        return MainThread() && OperationAllowed() && !match_call_reentry;
                    });
                    snapshot_scope_->Before();
                    diagnostic_stage="enumeration-sdk-match";
#endif
                    Require(!match_call_reentry && OperationAllowed());
                }, [&](A_Err error) {
                    const auto n = error == 0 ? strnlen(text, sizeof(text)) : 0;
                    const bool valid = error == 0 && n > 0 && n < sizeof(text);
                    Save("lookup-end", prefix + "phase=RETURN\nerror=" + std::to_string(error) +
                        "\nreentry=" + (match_call_reentry ? "YES" : "NO") +
                        "\noutput_valid=" + (valid ? "YES" : "NO") + "\nmatch_hex=" +
                        (valid ? Hex(std::string(text, n)) : std::string()) + "\nmonotonic_ms=" +
                        std::to_string(MonotonicMillis()) + "\n");
                    Require(!match_call_reentry && valid && OperationAllowed());
#ifdef AEHL_GUARDED_IDLE
                    Require(idle_protocol && idle_protocol->MatchReturned(idle_protocol->active(),1,error));
                    idle_return_deadline=startup_terminal::Clock::now()+std::chrono::seconds(10); // Fixed return→cleanup phase.
#endif
#ifdef AEHL_SNAPSHOT_MATCH
                    diagnostic_stage="snapshot-post";
                    snapshot_scope_->After();
                    diagnostic_stage="enumeration-sdk-match";
#endif
                });
        } else {
            match_error = effect_.value->AEGP_GetEffectMatchName(key, text);
        }
        Require(match_error == 0);
        const auto length = strnlen(text, sizeof(text)); Require(length > 0 && length < sizeof(text));
#ifdef AEHL_CHECK_EMPTY_DESTINATION
        if (!std::strcmp(text, calibration_guest_match)) {
            DiagnosticStage("simplest-unexpected-registration");
            throw std::runtime_error("Simplest already registered");
        }
#endif
#ifdef AEHL_TRACE_IDENTITY
        if (registry_observation && std::string(text, length) == calibration_match) {
            Require(MainThread() && OperationAllowed());
            const auto function = reinterpret_cast<std::uintptr_t>(effect_.value->AEGP_GetEffectMatchName);
            AEHL_TraceReaderBoundary(1, key, function, 0, 1);
            char repeated[AEGP_MAX_EFFECT_MATCH_NAME_SIZE]; std::memset(repeated, 0xff, sizeof(repeated));
            const auto error = effect_.value->AEGP_GetEffectMatchName(key, repeated);
            const auto repeated_length = strnlen(repeated, sizeof(repeated));
            const bool same = error == 0 && repeated_length == length &&
                repeated_length < sizeof(repeated) && std::memcmp(text, repeated, length) == 0;
            AEHL_TraceReaderBoundary(2, key, function, same ? 0u : 1u, 1);
            Require(same && OperationAllowed());
        }
#endif
#ifdef AEHL_SNAPSHOT_MATCH
        if (registry_observation && !match_receipt_consumed_)
            selection_.Discovery(key,std::string(text,length),calibration_match,MonotonicMillis());
#endif
        return std::string(text, length); }
#ifdef AEHL_SNAPSHOT_MATCH
    void BeginDiscovery() { Require(ObservationAllowed());selection_.Begin(MonotonicMillis()); }
    void CaptureSelected(std::int32_t key,const startup_names::Snapshot& snapshot) {
        Require(MainThread() && OperationAllowed() && !match_call_active && snapshot.complete && snapshot.exact==1);
        selection_.Arm(key,calibration_match,true,MonotonicMillis());
        const auto prefix=std::string("build=")+calibration_build+"\npid="+std::to_string(getpid())+
            "\nbirth="+std::to_string(Birth())+"\ntable="+std::to_string(reinterpret_cast<std::uintptr_t>(effect_.value))+"\n";
        Save("lookup-key","AEHL-CAL-MATCH-KEY-1\n"+prefix+"input="+std::to_string(selection_.candidate_previous)+
            "\nkey="+std::to_string(key)+"\nerror=0\nmonotonic_ms="+std::to_string(selection_.candidate_next_time)+"\n");
        Save("lookup-selection","AEHL-CAL-SELECTION-1\n"+prefix+
            "suite=AEGP Effect Suite\nversion=5\nacquisition="+std::to_string(suite_acquisition_id_)+
            "\nenumeration="+std::to_string(selection_.enumeration)+"\ncomplete=YES\npolicy=EXACT_RUN_MARKER_V1\ncandidates=1\nnext_event="+
            std::to_string(selection_.candidate_next)+"\ninput="+std::to_string(selection_.candidate_previous)+"\nkey="+std::to_string(key)+
            "\nnext_error=0\nnext_ms="+std::to_string(selection_.candidate_next_time)+"\ndiscovery_call="+std::to_string(selection_.candidate_call)+
            "\ndiscovery_error=0\ndiscovery_ms="+std::to_string(selection_.candidate_time)+"\nidentity_hex="+Hex(selection_.identity)+
            "\nexpected_hex="+Hex(calibration_match)+"\ncaptured_call=1\ncaptured_episode="+std::to_string(selection_.capture_episode)+
            "\nselection_ms="+std::to_string(MonotonicMillis())+"\nmember_continuity=UNKNOWN\n");
#ifdef AEHL_GUARDED_IDLE
        Require(idle_protocol && idle_protocol->SelectCurrent(idle_protocol->active(),1,selection_.capture_episode));
        idle_scope_deadline=startup_terminal::Clock::now()+std::chrono::seconds(40); // Fixed once at selection.
#endif
        const auto actual=Match(key);
        Require(actual==calibration_match); // Output equality is marker acceptance, not member continuity.
    }
#endif
    std::string Name(std::int32_t key) { diagnostic_stage="enumeration-sdk-name";
        char text[AEGP_MAX_EFFECT_NAME_SIZE]; std::memset(text, 0xff, sizeof(text));
        Require(effect_.value->AEGP_GetEffectName(key, text) == 0);
        const auto length = strnlen(text, sizeof(text)); Require(length > 0 && length < sizeof(text));
        return std::string(text, length); }
    bool ObservationAllowed() { return MainThread() && OperationAllowed(); }
#ifdef AEHL_CHECK_EMPTY_DESTINATION
    void CheckAbsent() const {
        Require(!queue_control && !std::strcmp(calibration_guest_match, "ADBE Simplest"));
        DiagnosticStage("simplest-destination");
        destination_.Verify();
        DiagnosticStage("simplest-guest-image");
        CheckGuestImage(false);
    }
#endif
    bool BeforeMutation() { if (!cleanup_ok) return false;
        GuardProject();
        Require(project_suite_.value->AEGP_GetProjectRootFolder(project_, &root_) == 0 && root_);
        Save("begin", std::string(calibration_build) + "\n"); return true; }
    bool PrepareColor() {
        if (!OperationAllowed()) return false;
        diagnostic_stage="color-engine";
        if (!NonOCIO()) return false;
        Save("color-engine","AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n");
        // Once has already proved blank/unsaved/unchanged, recorded begin and
        // entered PartialUnknown. This changes only that owned diagnostic project.
        AEGP_ProjBitDepth depth{};
        if (project_suite_.value->AEGP_GetProjectBitDepth(project_, &depth)) return false;
        if (depth != AEGP_ProjBitDepth_8) {
            Save("depth-started",std::string("AEHL-CAL-DEPTH-1\nbuild=")+calibration_build+
                "\nfrom_sdk_enum="+std::to_string(depth)+"\nto=8\n");
            if (!OperationAllowed() || project_suite_.value->AEGP_SetProjectBitDepth(project_,AEGP_ProjBitDepth_8)) return false;
            if (!OperationAllowed() || project_suite_.value->AEGP_GetProjectBitDepth(project_, &depth) ||
                depth != AEGP_ProjBitDepth_8) return false;
            Save("depth-adjusted","AEHL-CAL-DEPTH-8\n");
        }
        if (!OperationAllowed()) return false;
        Save("color-started","AEHL-CAL-COLOR-PREPARE-1\nworking_space=NONE\nlinear_blending=FALSE\nlinearized=FALSE\n");
        std::string color_route;
        try { color_route=Script(startup_color::script); }
        catch (...) { Save("color-diagnostic",startup_color::SDKFailure(diagnostic_stage)); throw; }
        if (color_route!="AEHL-CAL-COLOR-1\n") {
            Save("color-diagnostic",startup_color::Diagnostic(color_route)); return false;
        }
        if (!OperationAllowed()) return false;
        Save("color-adjusted",color_route);
        return true;
    }
    bool CreateFixture() {
        if (!PrepareColor()) return false;
        const A_Ratio aspect{1, 1}, fps{24, 1}; const A_Time duration{1, 1};
        std::vector<A_UTF16Char> name;
        for (const char* p = calibration_fixture; *p; ++p) name.push_back(static_cast<A_UTF16Char>(*p));
        name.push_back(0);
        if (comp_.value->AEGP_CreateComp(root_, name.data(), 64, 48, &aspect, &duration, &fps, &fixture_) || !fixture_) return false;
        if (!OperationAllowed()) return false;
        const AEGP_ColorVal color{1, 0, 0, 0};
        return comp_.value->AEGP_CreateSolidInComp(name.data(), 64, 48, &color,
                                                 fixture_, &duration, &layer_) == 0 && layer_;
    }
#if defined(AEHL_MARKER_BRIDGE) || (defined(AEHL_SAMPLE_REFERENCE) && !defined(AEHL_GENERIC_RUNTIME))
    std::int32_t bridge_key_ = 0, bridge_count_ = 0;
    std::string bridge_registry_;
    void ExpectBridge(std::int32_t key, std::int32_t count) {
        bridge_key_ = key;
        bridge_count_ = count;
    }
#ifdef AEHL_SIMPLEST_HOT
    void HotReceipt(const char* leaf, const char* phase) {
        Save(leaf, std::string("AEHL-SIMPLEST-HOT-1\nbuild=") + calibration_build +
             "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
             "\nkey=" + std::to_string(bridge_key_) + "\nrevision=" + std::to_string(hot_revision_) +
             "\nphase=" + phase + "\n");
    }
    void CheckHotProject() {
        Require(ObservationAllowed());
        const auto revision = BlankProjectRevision();
        DiagnosticStage("simplest-project-changed");
        Require(revision == hot_revision_ && cleanup_ok && ObservationAllowed());
    }
    void CheckHotFiles() {
        DiagnosticStage("simplest-selection-changed");
        Require(Read("request") == hot_request_ && Read("hot-installed") == hot_installed_);
        destination_.VerifyDirectory();
        selection_->Verify();
    }
    void BeginHot(const std::string& request, std::int64_t revision) {
        hot_request_ = request;
        hot_revision_ = revision;
        CheckHotProject();
        Require(!Exists("hot-installed") && !Exists("hot-connect") && Read("request") == hot_request_);
        CheckAbsent();
        selection_ = std::make_unique<simplest_hot::Selection>(
            request, calibration_guest_module, calibration_guest_sha256);
        HotReceipt("hot-ready", "READY");
    }
    // Each idle turn consumes at most one message. No sleeps or polling
    // inside the modal panel. An exception retires the whole request in Idle.
    bool PollHot() {
        Require(ObservationAllowed() && selection_);
        if (hot_installed_.empty()) {
            DiagnosticStage("simplest-installation");
            Require(!Exists("hot-connect"));
            if (!Exists("hot-installed")) return false;
            hot_installed_ = Read("hot-installed");
            destination_.VerifyDirectory();
            selection_->Install(hot_installed_);
            CheckHotFiles();
            CheckGuestImage(false);
            SampleCounter(false);
            CheckHotProject();
            const auto response = Script(std::string("(\n") + simplest_panel + "\n)(" +
                startup_queue::Quote(selection_->Bundle()) + "," + startup_queue::Quote(calibration_guest_sha256) + ")");
            DiagnosticStage("simplest-panel-selection");
            Require(response == "CONNECT" && !Exists("hot-connect"));
            CheckHotProject();
            CheckHotFiles();
            CheckGuestImage(false);
            SampleCounter(false);
            Require(!Exists("hot-connect") && ObservationAllowed());
            HotReceipt("hot-selected", "SELECTED");
            return false;
        }
        if (!Exists("hot-connect")) return false;
        DiagnosticStage("simplest-confirmation");
        selection_->Confirm(Read("hot-connect"));
        CheckHotProject();
        CheckHotFiles();
        HotReceipt("hot-accepted", "ACCEPTED");
        // Resolve the bridge and refuse duplicates while the project is
        // still blank. Only a successful connection can create the fixture.
        ObserveBridge(bridge_key_, false);
        return true;
    }
#endif
#ifdef AEHL_SIMPLEST_PROJECT
    std::unique_ptr<simplest_project::Selection> project_selection_;
    std::unique_ptr<SavedProject> copy_;
    std::unique_ptr<simplest_project::Bridge> project_bridge_;
    std::string original_, confirmation_, object_ids_;
    std::int64_t revision_ = 0;
    std::uint64_t previous_ = 0;

    std::string ProjectContext() const {
        return std::string("build=") + calibration_build + "\npid=" + std::to_string(getpid()) +
            "\nbirth=" + std::to_string(Birth()) + "\nkey=" + std::to_string(bridge_key_) + "\n";
    }
    void ProjectGuard() {
        DiagnosticStage("project-cleanup");
        Require(cleanup_ok);
        DiagnosticStage("project-current");
        Require(ObservationAllowed());
        DiagnosticStage("project-request");
        Require(Read("request") == original_);
        DiagnosticStage("project-bundle");
        project_selection_->Verify();
        if (copy_) {
            DiagnosticStage("project-copy");
            Require(copy_->Hash() == project_selection_->Hash());
        }
        if (!confirmation_.empty()) {
            DiagnosticStage("project-messages");
            Require(Read("project-ready") == original_ && Read("project-connect") == confirmation_);
        }
        DiagnosticStage("project-current-after-files");
        Require(ObservationAllowed());
    }
    std::string ProjectScript(const std::string& state) {
        const auto program = simplest_project::Script(calibration_fixture, calibration_match,
            calibration_control, deadline_, revision_, state, object_ids_);
        ProjectGuard();
        return Script(program);
    }
    void CheckPrepared() {
        ProjectGuard();
        if (project_selection_->Restart()) Require(BlankProjectRevision() == revision_);
        else {
            const auto check = ProjectScript("CHECK");
            DiagnosticStage("project-check-prepared");
            Require(check == "OK");
        }
        ProjectGuard();
    }
    void ProjectIds(const std::string& response) {
        DiagnosticStage("project-ids");
        std::string ids;
        for (const std::string label : {"comp_id=", "target_id=", "background_id="}) {
            const auto pos = response.find("\n" + label);
            Require(pos != response.npos && response.find("\n" + label, pos + 1) == response.npos);
            const auto start = pos + 1 + label.size(), end = response.find('\n', start);
            Require(end != response.npos && end > start && end - start <= 16 &&
                    response[start] != '0' && response.find_first_not_of("0123456789", start) == end);
            ids += label + response.substr(start, end - start) + "|";
        }
        if (object_ids_.empty()) object_ids_ = ids;
        Require(object_ids_ == ids);
    }
    std::int64_t CurrentRevision() {
        ProjectGuard();
        const auto value = Script("String(app.project.revision)");
        DiagnosticStage("project-current-revision");
        const auto number = std::stoll(value);
        Require(number > 0 && number <= 9007199254740991LL && value == std::to_string(number));
        return number;
    }
    // A project opened by JSX was visible to its script while the SDK reported
    // no unique project. Use the same SDK transition as SaveAndReopen. Never
    // close anything except the checked clean input or the owned blank.
    void OpenProjectFixture() {
        ProjectGuard();
        const auto* p = project_suite_.value;
        DiagnosticStage("project-open-api");
        Require(!reference_ && p->AEGP_NewProject && p->AEGP_OpenProjectFromPath);
        const auto path = std::string(calibration_control) + (copy_ ? "/Project.aep" : "/Input.aep");
        startup_queue::Quote(path);
        std::vector<A_UTF16Char> wide(path.begin(), path.end());
        wide.push_back(0);
        std::unique_ptr<SavedProject> input;
        std::string digest;
        if (!copy_) {
            const auto created = ProjectScript("CREATE");
            DiagnosticStage("project-create");
            Require(created.rfind("AEHL-PROJECT-INPUT-1\n", 0) == 0);
            revision_ = std::stoll(startup_queue::ReferenceRevisionLine(created, revision_));
            ProjectIds(created);
            ProjectGuard();
            GuardProject();
            DiagnosticStage("project-input-file");
            input = std::make_unique<SavedProject>("Input.aep");
            digest = input->Hash();
            const auto checked = ProjectScript("INPUT");
            DiagnosticStage("project-input-identity");
            Require(checked == "OK" && input->Hash() == digest);
            GuardProject();
            ProjectGuard();
            root_ = nullptr;
            AEGP_ProjectH fresh = nullptr;
            DiagnosticStage("project-new");
            diagnostic_host_error = p->AEGP_NewProject(&fresh);
            diagnostic_host_error_known = true;
            Require(!diagnostic_host_error && fresh);
            project_ = fresh;
            revision_ = BlankProjectRevision();
        }
        ProjectGuard();
        DiagnosticStage("project-before-open-file");
        if (input) Require(input->Hash() == digest);
        Require(revision_ > 0 && BlankProjectRevision() == revision_);
        ProjectGuard();
        root_ = nullptr;
        const auto blank_revision = revision_;
        AEGP_ProjectH opened = nullptr;
        DiagnosticStage("project-open");
        diagnostic_host_error = p->AEGP_OpenProjectFromPath(wide.data(), &opened);
        diagnostic_host_error_known = true;
        Require(!diagnostic_host_error && opened);
        project_ = opened;
        GuardProject();
        ProjectGuard();
        DiagnosticStage("project-after-open-file");
        if (input) Require(input->Hash() == digest);
        DiagnosticStage("project-after-open-color");
        Require(NonOCIO());
        revision_ = CurrentRevision();
        const auto checked = ProjectScript(copy_ ? "FINAL" : "INPUT");
        DiagnosticStage("project-after-open-identity");
        Require(checked == "OK");
        GuardProject();
        ProjectGuard();
        DiagnosticStage("project-open-proof");
        Save("project-open", "AEHL-PROJECT-OPEN-1\n" + ProjectContext() +
            "project_sha256=" + (copy_ ? copy_->Hash() : digest) +
            "\nrevision_before=" + std::to_string(blank_revision) +
            "\nrevision_after=" + std::to_string(revision_) + "\n");
    }
    void ProjectFrame(const std::string& state) {
        const bool connected = state != "BEFORE";
        const bool applied = connected && state != "AFTER";
        const bool enabled = applied && state != "OFF";
        ProjectGuard();
        DiagnosticStage("project-image-before-frame");
        CheckGuestImage(connected);
        DiagnosticStage("project-counter-before-frame");
        const auto before = SampleCounter(connected);
        Require(!connected || before == previous_);
        const auto id = std::string(calibration_build).substr(41) + "-" + state;
        Save(("started-" + state).c_str(), id + "\n");
        const auto response = [&] {
            if (!connected) return ProjectScript(state);
            RenderObservation observation{state, bridge_key_};
            return ProjectScript(state);
        }();
        DiagnosticStage("project-response");
        Save(("response-" + state).c_str(), response);
        Require(response.rfind("AEHL-CAL-QUEUE-1\nstatus=DONE\n", 0) == 0);
        DiagnosticStage("project-revision");
        const auto line = startup_queue::ReferenceRevisionLine(response, revision_);
        ProjectIds(response);
        ProjectGuard();
        DiagnosticStage("project-color-after-frame");
        Require(NonOCIO());
        DiagnosticStage("project-image-after-frame");
        CheckGuestImage(connected);
        DiagnosticStage("project-counter-after-frame");
        const auto after = SampleCounter(connected);
        DiagnosticStage("project-counter-delta");
        Require(enabled ? after > before : after == before);
        if (connected) previous_ = after;
        if (applied) {
            SampleCheck check{state.c_str()};
            try { CheckSampleKey(check, ReopenedLayer(check), bridge_key_); }
            catch (...) { check.Refusal(bridge_key_); throw; }
        }
        ProjectGuard();
        DiagnosticStage("project-metadata");
        Save(("metadata-" + state).c_str(), std::string("AEHL-REFERENCE-1\nbuild=") + calibration_build +
            "\nkey=" + std::to_string(bridge_key_) + "\nstate=" + state + "\nrequest=" + id +
            "\nopacity=" + (!applied ? "NA" : state == "A" || state == "OFF" ? "20" : "60") +
            "\nscene=SHIFT16_RED\ncounter_before=" + (connected ? std::to_string(before) : "NA") +
            "\ncounter_after=" + (connected ? std::to_string(after) : "NA") +
            "\nworking_space=NONE\nrevision_before=" + std::to_string(revision_) + "\nrevision=" + line);
        revision_ = std::stoll(line);
    }
    void BeginProject(const std::string& request, std::int64_t revision) {
        DiagnosticStage("project-version");
        original_ = request;
        revision_ = revision;
        project_selection_ = std::make_unique<simplest_project::Selection>(
            request, calibration_guest_module, calibration_guest_sha256);
        Require(!Exists("project-connect") && !Exists("project-ready"));
        if (project_selection_->Restart()) copy_ = std::make_unique<SavedProject>();
        else Require(!Exists("Project.aep"));
        ProjectGuard();
        DiagnosticStage("project-initial-guest");
        CheckGuestImage(false);
        DiagnosticStage("project-initial-bridge");
        project_bridge_ = std::make_unique<simplest_project::Bridge>(
            resident_binding::Pin{calibration_marker_module, Digest(calibration_marker_sha256)},
            project_selection_->Restart());
        DiagnosticStage("project-initial-counter");
        if (!project_bridge_->Absent()) SampleCounter(false);
        DiagnosticStage("project-consume");
        Require(Consume() && BlankProjectRevision() == revision_ && BeforeMutation());
        if (!copy_) {
            Require(PrepareColor() && ObservationAllowed());
            revision_ = CurrentRevision();
            Require(revision_ >= revision);
            OpenProjectFixture();
            ProjectFrame("BEFORE");
            const auto probes = ProjectScript("NEGATIVES");
            DiagnosticStage("project-negative-probes");
            Require(probes == "CANCEL|CLOSE|TIMEOUT");
            Save("project-negatives", "CANCEL|CLOSE|TIMEOUT");
        } else {
            Require(NonOCIO());
            Save("color-engine","AEHL-CAL-COLOR-ENGINE-1\nocio=FALSE\n");
        }
        CheckPrepared();
        Require(!Exists("project-connect"));
        const auto response = Script(std::string("(\n") + simplest_panel + "\n)(" +
            startup_queue::Quote(project_selection_->Bundle()) + "," + startup_queue::Quote(calibration_guest_sha256) + ",true)");
        DiagnosticStage("project-panel");
        Require(response == "CONNECT");
        CheckPrepared();
        DiagnosticStage("project-panel-guest");
        CheckGuestImage(false);
        DiagnosticStage("project-panel-bridge");
        project_bridge_->Verify();
        if (!project_bridge_->Absent()) SampleCounter(false);
        Require(!Exists("project-connect") && ObservationAllowed());
        Save("project-ready", request);
    }
    bool PollProject() {
        DiagnosticStage("project-confirmation");
        Require(ObservationAllowed());
        if (!Exists("project-connect")) return false;
        confirmation_ = Read("project-connect");
        project_selection_->Confirm(confirmation_);
        CheckPrepared();
        DiagnosticStage("project-admit-guest");
        CheckGuestImage(false);
        DiagnosticStage("project-admit-bridge");
        const auto loaded = project_bridge_->Admit([this] {
            Require(copy_ && project_selection_->Restart() && !confirmation_.empty());
            CheckPrepared();
            DiagnosticStage("project-bridge-load");
        });
        DiagnosticStage("project-admit-counter");
        SampleCounter(false);
        CheckPrepared();
        Save("project-bridge", "AEHL-PROJECT-BRIDGE-1\n" + ProjectContext() +
            "sha256=" + calibration_marker_sha256 + "\nmode=" + (loaded ? "LOADED" : "RESIDENT") + "\n");
        ObserveBridge(bridge_key_, false);
        CheckPrepared();
        if (copy_) {
            OpenProjectFixture();
            ProjectFrame("RESTART");
        } else {
            for (const auto state : {"AFTER", "A", "OFF", "B"}) ProjectFrame(state);
        }
        DiagnosticStage("project-final-bridge");
        project_bridge_->Verify();
        ObserveBridge(bridge_key_, true);
        const auto final_check = ProjectScript("FINAL");
        DiagnosticStage("project-final-check");
        Require(final_check == "OK");
        ProjectGuard();
        const auto digest = copy_ ? copy_->Hash() : SavedProject{}.Hash();
        Require(previous_ == SampleCounter(true) && ObservationAllowed());
        const auto owner = std::string("build=") + calibration_build +
            "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) + "\n";
        Save("project-final", "AEHL-PROJECT-1\n" + owner + "key=" + std::to_string(bridge_key_) +
            "\nproject_sha256=" + digest + "\nrevision=" + std::to_string(revision_) + "\n");
        Save("cleanup-safe", "AEHL-CAL-CLEANUP-1\n" + owner + "AEHL-CAL-OWNED-1\n" +
            std::to_string(revision_) + "\n");
        return true;
    }
#endif
    void ObserveBridge(std::int32_t key, bool connected) {
        Require(ObservationAllowed() && key == bridge_key_ && key > 0 && Count() == bridge_count_ &&
                bridge_count_ > 0 && bridge_count_ <= 8192);
        std::set<std::int32_t> seen;
        std::int32_t cursor = 0;
        int bridges = 0, guests = 0;
        std::string registry;
        for (int i = 0; i < bridge_count_; ++i) {
            Require(ObservationAllowed());
            cursor = Next(cursor);
            Require(cursor && seen.insert(cursor).second);
            const auto match = Match(cursor);
            if (match == calibration_match) {
                Require(cursor == key && Name(key) == calibration_name);
                ++bridges;
            }
            if (match == calibration_guest_match) ++guests;
            registry += std::to_string(cursor) + "=" + match + '\0';
        }
        const char* terminal = nullptr;
        Require(ObservationAllowed() && ExplicitEnd(cursor, &terminal) && Count() == bridge_count_);
        DiagnosticStage("registry-target-count");
        Require(bridges == 1 && guests == (std::strcmp(calibration_match, calibration_guest_match) == 0 ? 1 : 0));
        const auto hash = resident_binding::Hash({registry.begin(), registry.end()});
        const auto digest = Hex(std::string(hash.begin(), hash.end()));
        DiagnosticStage("registry-identity");
        if (connected || !bridge_registry_.empty()) Require(digest == bridge_registry_);
        else bridge_registry_ = digest;

        std::ostringstream inventory;
        inventory << "\nbuild=" << calibration_build << "\npid=" << getpid()
            << "\nbirth=" << Birth() << "\nkey=" << key << "\ncount=" << bridge_count_
            << "\ntraversed=" << seen.size() << "\nterminal=" << terminal << "\nregistry_sha256=" << digest
            << "\nguest_matches=" << guests;
#ifdef AEHL_SAMPLE_REFERENCE
#ifdef AEHL_SIMPLEST
        constexpr auto schema = "AEHL-SIMPLEST-1";
        const char* receipt = connected ? "simplest-after" : "simplest-before";
#else
        constexpr auto schema = "AEHL-GAIN-1";
        const char* receipt = connected ? "gain-after" : "gain-before";
#endif
        std::ostringstream log;
        log << schema << inventory.str() << "\ntarget_matches=" << bridges
            << "\nguest_sha256=" << calibration_guest_sha256
            << "\nphase=" << (connected ? "AFTER" : "BEFORE");
#ifdef AEHL_PARAMETER_BRIDGE
        DiagnosticStage("registry-guest-image");
        CheckGuestImage(connected);
        DiagnosticStage("registry-bridge-counter");
        SampleCounter(connected);
#ifdef AEHL_CHECK_EMPTY_DESTINATION
#ifdef AEHL_SIMPLEST_HOT
        if (!selection_) {
            receipt = "simplest-absent";
#endif
        DiagnosticStage("simplest-destination-final");
        Require(!connected && ObservationAllowed());
        const auto directory = destination_.Verify();
        const auto& uuid = simplest_absence::guest_uuid;
        log << "\nmode=absence\nguest_image=ABSENT\nguest_file=ABSENT"
            << "\nguest_uuid=" << Hex(std::string(uuid.begin(), uuid.end()))
            << "\nguest_module_hex=" << Hex(calibration_guest_module)
            << "\ndirectory_dev=" << directory.st_dev << "\ndirectory_ino=" << directory.st_ino;
        Save(receipt, log.str() + "\n");
        return;
#ifdef AEHL_SIMPLEST_HOT
        }
#endif
#endif
        log << "\nmode=bridge\nguest_image=" << (connected ? "EXACT_OWN_RESIDENT_IMAGE" : "ABSENT");
#else
        if (connected) CheckGuestImage(true);
        log << "\nmode=native\nguest_image=" << (connected ? "EXACT_OWN_RESIDENT_IMAGE" : "NOT_REQUIRED");
#endif
        Save(receipt, log.str() + "\n");
#if defined(AEHL_PARAMETER_BRIDGE) && !defined(AEHL_SIMPLEST_ABSENCE)
        if (!connected) {
#ifdef AEHL_SIMPLEST_BRIDGE
            DiagnosticStage("simplest-bridge-symbol");
            const auto bridge = resident_binding::Resolve(
                {calibration_marker_module, Digest(calibration_marker_sha256)}, {"_AEHL_SimplestConnect"});
            using Connect = bool (*)(SPBasicSuite*) noexcept;
            const auto connect = reinterpret_cast<Connect>(const_cast<void*>(
                bridge.functions.at("_AEHL_SimplestConnect")));
#ifdef AEHL_SIMPLEST_HOT
            CheckHotProject();
            CheckHotFiles();
#endif
#ifdef AEHL_SIMPLEST_PROJECT
            Require(!confirmation_.empty());
            DiagnosticStage("project-connect-bridge");
            project_bridge_->Verify();
            CheckPrepared();
#endif
            DiagnosticStage("simplest-bridge-connect");
            Require(ObservationAllowed() && basic && connect(basic));
            DiagnosticStage("simplest-guest-image");
#else
            const auto bridge = resident_binding::Resolve(
                {calibration_marker_module, Digest(calibration_marker_sha256)}, {"_AEHL_BridgeConnect"});
            using Connect = bool (*)() noexcept;
            Require(ObservationAllowed() && reinterpret_cast<Connect>(const_cast<void*>(
                bridge.functions.at("_AEHL_BridgeConnect")))());
#endif
            CheckGuestImage(true);
            DiagnosticStage("bridge-initial-counter");
            Require(SampleCounter(true) == 0);
#ifdef AEHL_SIMPLEST_HOT
            CheckHotFiles();
            DiagnosticStage("simplest-repeat");
            Require(ObservationAllowed() && !connect(basic) && SampleCounter(true) == 0);
            CheckGuestImage(true);
            CheckHotProject();
            HotReceipt("hot-repeat", "REPEAT_REFUSED");
#endif
        }
#endif
#else
        const auto bridge = resident_binding::Resolve({calibration_marker_module, Digest(calibration_marker_sha256)},
            {"_AEHL_BridgeConnect", "_AEHL_BridgeState", "_AEHL_MarkerBuildIdentity"});
        using Build = const char* (*)() noexcept;
        Require(std::strcmp(reinterpret_cast<Build>(const_cast<void*>(
            bridge.functions.at("_AEHL_MarkerBuildIdentity")))(), calibration_build) == 0);
        std::ostringstream log;
        log << "AEHL-BRIDGE-1" << inventory.str() << "\nbridge_matches=" << bridges
            << "\nguest_build=" << calibration_guest_build << "\nguest_match_hex=" << Hex(calibration_guest_match)
            << "\nguest_sha256=" << calibration_guest_sha256
            << "\nconnected=" << (connected ? "YES" : "NO")
            << "\nguest_image=" << (connected ? "EXACT_OWN_RESIDENT_IMAGE" : "ABSENT") << '\n';
        CheckGuestState(bridge, connected, log);
        Save(connected ? "bridge-after" : "bridge-before", log.str());
        if (!connected) {
            using Connect = bool (*)() noexcept;
            Require(ObservationAllowed() && reinterpret_cast<Connect>(const_cast<void*>(
                bridge.functions.at("_AEHL_BridgeConnect")))());
            std::ostringstream setup;
            CheckGuestState(bridge, true, setup);
        }
#endif
    }
#endif
#ifdef AEHL_GENERIC_BRIDGE
#ifdef AEHL_GENERIC_RUNTIME
    std::unique_ptr<generic_effect::Candidate> candidate_;
    generic_effect::Selection generic_selection{};
    std::string pick_, choice_, descriptor_, catalog_;
    std::int64_t pick_revision_ = 0;

#ifdef AEHL_PICK_RENDER
    std::string reload_;
    void CheckReload() const {
        if (reload_.empty()) Require(!Exists("pick-reload") && !Exists("pick-refreshed"));
        else Require(Read("pick-reload") == reload_ && Read("pick-refreshed") == reload_);
    }
    void Reload(const std::string& text) {
        DiagnosticStage("runtime-reload");
        const auto guard = [&] {
            Require(!generic_auto && reload_.empty() && pick_.empty() && !Exists("pick-refreshed") &&
                    !Exists("generic-pick") && !Exists("generic-choice") && !Exists("generic-catalog") &&
                    !Exists("generic-candidate") && !Exists("absence-request") && !Exists("absence-proof") &&
                    !Exists("request") && Read("pick-reload") == text && cleanup_ok && ObservationAllowed());
            ExclusionDirectory(true);
        };
        pick_revision_ = BlankProjectRevision();
        Require(pick_revision_ > 0);
        guard();
        const auto response = Script(std::string("(\n") + effect_picker + "\n)([]," +
            std::to_string(deadline_) + ",undefined,undefined,undefined,true)");
        DiagnosticStage("runtime-reload-result");
        Require(response == "RELOAD" && BlankProjectRevision() == pick_revision_);
        guard();
        reload_ = text;
        Save("pick-refreshed", text);
    }
#endif
    void CheckCatalog() {
#ifdef AEHL_PICK_RENDER
        CheckReload();
#endif
        Require(catalog_.empty() ? !Exists("generic-catalog") :
            Read("generic-catalog", generic_effect::Candidate::catalog_limit) == catalog_);
    }
    void Pick(const std::string& pick, const std::string& catalog_digest) {
        DiagnosticStage("runtime-pick-guard");
        Require(!generic_auto && pick_.empty() && !Exists("generic-choice") &&
                !Exists("generic-candidate") && !Exists("request"));
#ifdef AEHL_PICK_RENDER
        CheckReload();
        if (!reload_.empty()) Require(BlankProjectRevision() == pick_revision_);
#endif
        pick_ = pick;
        pick_revision_ = BlankProjectRevision();
        Require(pick_revision_ > 0 && ObservationAllowed() && cleanup_ok);
        DiagnosticStage("runtime-catalog");
        std::vector<std::string> paths;
        auto args = std::string("[],") + std::to_string(deadline_);
        if (!catalog_digest.empty()) {
            catalog_ = Read("generic-catalog", generic_effect::Candidate::catalog_limit);
            Require(resident_binding::Hash({catalog_.begin(), catalog_.end()}) == Digest(catalog_digest));
            paths = generic_effect::Candidate::Catalog(catalog_);
            args += ",undefined,undefined,[";
            for (const auto& item : paths) {
#ifndef AEHL_PICK_RENDER
                Require(std::filesystem::canonical(item) == item && std::filesystem::is_directory(item));
#endif
                if (args.back() != '[') args += ',';
                args += startup_queue::Quote(item);
            }
            args += "]";
        }
#ifdef AEHL_PICK_RENDER
        // The external launcher inspects the selected original. This
        // process can see the staged copy only, even for a listed path.
        if (catalog_digest.empty()) args += ",undefined,undefined,[]";
        args += ",true";
#endif
        CheckCatalog();
        Require(ObservationAllowed());
        const auto path = Script(std::string("(\n") + effect_picker + "\n)(" + args + ")");
        DiagnosticStage("runtime-pick-result");
        CheckCatalog();
#ifdef AEHL_PICK_RENDER
        Require(!Exists("absence-request") && !Exists("absence-proof"));
#else
        Require(paths.empty() || std::binary_search(paths.begin(), paths.end(), path));
#endif
        Require(path.size() <= 1024 && resident_binding::Path(path) &&
                std::filesystem::path(path).extension() == ".plugin" &&
                path.find_first_of("%\\") == path.npos && !startup_queue::Quote(path).empty());
        Require(Read("generic-pick") == pick && !Exists("request") && !Exists("generic-candidate") &&
                BlankProjectRevision() == pick_revision_ && cleanup_ok && ObservationAllowed());
        choice_ = path + "\n";
        Save("generic-choice", choice_);
    }
#ifdef AEHL_PICK_RENDER
    void CheckChoice(const generic_effect::Absence& probe) {
        CheckCatalog();
        Require(ObservationAllowed() && probe.deadline == deadline_ && !choice_.empty() &&
                Read("generic-pick") == pick_ && Read("generic-choice", 1025) == choice_ &&
                generic_effect::Absence::Hash(choice_.substr(0, choice_.size()-1)) == probe.source_sha256 &&
                BlankProjectRevision() == pick_revision_ && !Exists("generic-candidate"));
    }
#endif
    void CheckCandidate() {
        DiagnosticStage("runtime-descriptor-check");
        CheckCatalog();
        Require(Read("generic-candidate", generic_effect::Candidate::limit) == descriptor_);
        const auto& source = candidate_->Original();
#ifdef AEHL_REQUIRE_ABSENCE
        CheckExclusion();
#ifdef AEHL_PICK_RENDER
        Require(exclusion->slot == static_cast<int>(slotset_index) &&
                exclusion->flags == generic_selection.flags && exclusion->flags2 == generic_selection.flags2 &&
                exclusion->source_sha256 == generic_effect::Absence::Hash(source) &&
                exclusion->match == generic_selection.match && exclusion->uuid == generic_selection.uuid);
#else
        if (slotset_index == 2) {
            // The host deliberately cannot read the excluded original. Bind
            // its approved source path to the launcher's external pin. The
            // independently signed private inventory is checked as usual.
            Require(exclusion->source_sha256 == generic_effect::Absence::Hash(source) &&
                    exclusion->match == generic_selection.match && exclusion->uuid == generic_selection.uuid);
        } else
#endif
#endif
#ifndef AEHL_PICK_RENDER
        Require(std::filesystem::canonical(source) == source && std::filesystem::is_directory(source));
#endif
#ifdef AEHL_GENERIC_PROJECT
        CheckPanelCatalog();
        Require(Read(Leaf("panel-ack-",connect_seq_).c_str()) == panel_selected_ack_);
#else
        if (generic_auto) Require(!Exists("generic-choice") && !Exists("generic-pick"));
        else Require(Read("generic-pick") == pick_ && Read("generic-choice", 1025) == choice_);
#endif
    }
    void Select(const std::string& digest) {
        DiagnosticStage("runtime-descriptor");
        Require(!candidate_ && deadline_ > Now());
        descriptor_ = Read("generic-candidate", generic_effect::Candidate::limit);
        const auto root = std::filesystem::path(calibration_control).parent_path()
#ifdef AEHL_SCENE_PAIR
            / PairName()
#endif
            / "private";
        candidate_ = std::make_unique<generic_effect::Candidate>(descriptor_, root.string(),
            calibration_build, calibration_token, getpid(), Birth(), deadline_,
#ifdef AEHL_GENERIC_SLOTSET
            ActiveSlot().flags, ActiveSlot().flags2, true, true
#else
            generic_flags, generic_flags2
#ifdef AEHL_GENERIC_UNIVERSAL
            , true
#endif
#endif
        );
        DiagnosticStage("runtime-descriptor-binding");
        Require(candidate_->Digest() == digest && (generic_auto || choice_ == candidate_->Original() + "\n"));
        generic_selection = candidate_->View();
        CheckCandidate();
    }
#endif
#ifdef AEHL_GENERIC_UNIVERSAL
    std::unique_ptr<simplest_project::Bridge> slot_;
#endif
    generic_effect::Source generic_source_;
    std::string generic_registry_, generic_request_;
    std::int32_t generic_key_ = 0, generic_count_ = 0;

    static auto GenericSlot() {
        const auto shell = resident_binding::Resolve({calibration_marker_module, Digest(calibration_marker_sha256)},
            {"_AEHL_GenericConnect", "_AEHL_GenericState", "_AEHL_MarkerBuildIdentity"});
        const auto build = reinterpret_cast<const char* (*)() noexcept>(
            const_cast<void*>(shell.functions.at("_AEHL_MarkerBuildIdentity")));
        Require(!std::strcmp(build(), calibration_build));
        return shell;
    }
    static generic_effect::State GenericState() {
        const auto shell = GenericSlot();
        generic_effect::State state;
        Require(reinterpret_cast<generic_effect::ReadState>(
            const_cast<void*>(shell.functions.at("_AEHL_GenericState")))(&state));
        return state;
    }
#ifdef AEHL_GENERIC_UNIVERSAL
    static std::string DispatchFields(const generic_effect::State& s, bool failure) {
        constexpr const char* stages[] = {"NONE", "QUERY_ENTER", "QUERY_EXIT", "PRE_ENTER", "PRE_EXIT"};
        Require(s.stage <= generic_effect::State::PreExit);
        std::ostringstream fields;
        fields << "query_enter=" << s.query_enter << "\nquery_exit=" << s.query_exit
               << "\nquery_error=" << s.query_error << "\npre_enter=" << s.pre_enter
               << "\npre_exit=" << s.pre_exit << "\npre_error=" << s.pre_error
               << (failure ? "\ndispatch_stage=" : "\nstage=") << stages[s.stage]
               << (failure ? "\ndispatch_error=" : "\nerror=") << s.dispatch_error << '\n';
        return fields.str();
    }
#endif
    bool GenericImage() {
        const auto image = resident_binding::Resolve({generic_source_.binary.string(), Digest(generic_selection.sha256)},
            {"_" + generic_source_.entry});
        return generic_source_.Bound(const_cast<void*>(image.functions.at("_" + generic_source_.entry)));
    }
    std::uint64_t GenericCounter() {
        const auto s = GenericState();
        Require(s.phase == 2 && !s.failures);
        return s.renders + s.smart_renders;
    }
    void GenericEvidence(const char* leaf, bool connected) {
#ifdef AEHL_GENERIC_RUNTIME
        CheckCandidate();
#endif
        DiagnosticStage("generic-registry");
        Require(ObservationAllowed() && cleanup_ok && generic_count_ > 0 && generic_count_ <= 8192 &&
                Count() == generic_count_ && Read("request") == generic_request_);
        std::set<std::int32_t> seen;
        std::int32_t cursor = 0;
        int slots = 0, guests = 0;
#ifdef AEHL_GENERIC_SLOTSET
#ifdef AEHL_CLASS_CATALOG
        std::map<std::string, const char*> remaining;
        for (const auto& slot : generic_slots::slots)
            Require(remaining.emplace(slot.match, slot.name).second);
#else
        std::set<std::string> matches;
#endif
#endif
        std::string registry;
        for (int i = 0; i < generic_count_; ++i) {
            Require(ObservationAllowed());
            cursor = Next(cursor);
            Require(cursor && seen.insert(cursor).second);
            const auto match = Match(cursor);
            if (match == calibration_match) {
                Require(cursor == generic_key_ && Name(cursor) == calibration_name);
                ++slots;
            }
#ifdef AEHL_CLASS_CATALOG
            const auto found = remaining.find(match);
            if (found != remaining.end()) {
                Require(found->second && Name(cursor) == found->second && match != generic_selection.match);
                found->second = nullptr;
            }
#elif defined(AEHL_GENERIC_SLOTSET)
            for (const auto& slot : generic_slots::slots) {
                if (match == slot.match)
                    Require(matches.insert(match).second && Name(cursor) == slot.name &&
                            match != generic_selection.match);
            }
#endif
            if (match == generic_selection.match) ++guests;
            registry += std::to_string(cursor) + "=" + match + '\0';
        }
        const char* terminal = nullptr;
#ifdef AEHL_CLASS_CATALOG
        for (const auto& item : remaining) Require(!item.second);
#elif defined(AEHL_GENERIC_SLOTSET)
        Require(matches.size() == slot_count);
#endif
        Require(slots == 1 && guests <= 1 && ExplicitEnd(cursor, &terminal) && Count() == generic_count_);
        const auto hash = resident_binding::Hash({registry.begin(), registry.end()});
        const auto digest = Hex(std::string(hash.begin(), hash.end()));
#ifdef AEHL_REQUIRE_ABSENCE
        DiagnosticStage("excluded-registry");
        CheckExclusion();
        Require(digest == exclusion->registry && generic_count_ == exclusion->count);
#ifdef AEHL_PICK_RENDER
        Require(!guests && generic_source_.binary.filename() == exclusion->basename);
        if (!connected) exclusion->Image();
#else
        if (slotset_index == 2)
            Require(!guests && generic_source_.binary.filename() == exclusion->basename);
        if (slotset_index == 1 || !connected) exclusion->Image();
#endif
#endif
        if (generic_registry_.empty()) generic_registry_ = digest;
        Require(generic_registry_ == digest);
        DiagnosticStage("generic-image");
        Require(generic_source_.Check() && (connected ? GenericImage() : generic_source_.Image(false)));
#ifdef AEHL_GENERIC_UNIVERSAL
        if (!slot_) {
#ifdef AEHL_GENERIC_SLOTSET
            Save("slotset-selected", std::string("AEHL-SLOTSET-1\nbuild=") + calibration_build +
                "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
                "\nslot=" + std::to_string(slotset_index) + "\nkey=" + std::to_string(generic_key_) +
                "\nmatch_hex=" + Hex(calibration_match) + "\nsha256=" + calibration_marker_sha256 +
                "\nflags=" + std::to_string(ActiveSlot().flags) +
                "\nflags2=" + std::to_string(ActiveSlot().flags2) + "\n");
#endif
            DiagnosticStage("generic-slot-load");
            using Shell = simplest_project::Bridge;
            slot_ = std::make_unique<Shell>(resident_binding::Pin{calibration_marker_module, Digest(calibration_marker_sha256)},
                                           true, Shell::Kind::Universal);
            const auto loaded = slot_->Admit([this] {
                CheckCandidate();
                Require(ObservationAllowed() && cleanup_ok && Read("request") == generic_request_);
            });
            Save("generic-slot", std::string("AEHL-GENERIC-SLOT-1\nbuild=") + calibration_build +
                "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
                "\nkey=" + std::to_string(generic_key_) + "\nbinding=" + (loaded ? "LOADED" : "RESIDENT") +
                "\nsha256=" + calibration_marker_sha256 + "\n");
        }
        slot_->Verify();
#endif
        DiagnosticStage("generic-slot");
        const auto s = GenericState();
        DiagnosticStage("generic-state");
        std::ostringstream out;
        out << "AEHL-GENERIC-1\nbuild=" << calibration_build << "\npid=" << getpid() << "\nbirth=" << Birth()
            << "\nkey=" << generic_key_ << "\ncount=" << generic_count_ << "\ntraversed=" << seen.size()
            << "\nterminal=" << terminal << "\nregistry_sha256=" << digest << "\nguest_matches=" << guests
            << "\nsha256=" << generic_selection.sha256 << "\nuuid=" << generic_selection.uuid
            << "\nentry=" << generic_selection.entry << "\nmatch_hex=" << Hex(generic_selection.match)
            << "\nimage=" << (connected ? "EXACT_RESIDENT_IMAGE" : "ABSENT")
            << "\nphase=" << s.phase << "\nflags=" << s.flags << "\nflags2=" << s.flags2
            << "\neffect_version=" << s.effect_version << "\nparams=" << s.params
            << "\nglobal=" << s.global << "\nparameters=" << s.parameters << "\nsequences=" << s.sequences
            << "\nrenders=" << s.renders << "\npre_renders=" << s.pre_renders << "\nsmart_renders=" << s.smart_renders
            << "\nfailures=" << s.failures << "\nerror=" << s.error << "\ncommand=" << s.command << '\n';
        Save(leaf, out.str());
        DiagnosticStage(connected ? "generic-lifecycle" : "generic-early-command");
        Require(ObservationAllowed() && s.phase == (connected ? 2u : 0u) && !s.failures);
        if (!std::strcmp(leaf, "generic-after")) {
            DiagnosticStage("generic-effect-flags");
            Require(s.flags == generic_selection.flags && s.flags2 == generic_selection.flags2);
            DiagnosticStage("generic-effect-version");
            Require(s.effect_version == generic_selection.effect_version);
            DiagnosticStage("generic-setup-counts");
            Require(s.global && s.parameters && s.sequences);
#ifdef AEHL_GENERIC_PROJECT
            Require(s.params >= 1 && s.params <= 1024);
#else
            DiagnosticStage("generic-render-counts");
#ifdef AEHL_CLASS_CATALOG
            const bool smart = (s.flags2 & PF_OutFlag2_SUPPORTS_SMART_RENDER) != 0;
            Require(smart ? s.smart_renders > 0 : s.renders && !s.smart_renders && !s.pre_renders);
#elif defined(AEHL_PICK_RENDER)
            Require(s.smart_renders >= 1);
#else
            Require(s.renders + s.smart_renders >= 2);
#endif
            // PF_OutData::num_params includes the implicit layer. The JSX
            // property group is a separate view, checked by the scene script.
            DiagnosticStage("generic-sdk-param-count");
#ifdef AEHL_GENERIC_UNIVERSAL
            Require(s.params >= 1 && s.params <= 1024);
            DiagnosticStage("generic-smart-render-counts");
#ifdef AEHL_PICK_RENDER
            Require(s.pre_renders >= s.smart_renders);
#elif defined(AEHL_GENERIC_SLOTSET)
            Require(s.smart_renders >= (slotset_index == 2 ? 2u : 7u) && s.pre_renders >= s.smart_renders);
#else
            Require(s.smart_renders >= 3 && s.pre_renders >= s.smart_renders);
#endif
            DiagnosticStage("generic-dispatch");
            Save("generic-dispatch", std::string("AEHL-GENERIC-DISPATCH-1\nbuild=") + calibration_build +
                 "\n" + DispatchFields(s, false));
            Require(s.query_enter == s.query_exit && s.pre_enter == s.pre_exit && s.pre_exit == s.pre_renders &&
                    !s.query_error && !s.pre_error && !s.dispatch_error &&
#ifdef AEHL_CLASS_CATALOG
                    ((!s.pre_exit && !s.query_exit && s.stage == generic_effect::State::None) ||
                     (s.query_exit && s.stage == generic_effect::State::QueryExit) ||
                     (s.pre_exit && s.stage == generic_effect::State::PreExit)));
#else
                    (s.stage == generic_effect::State::QueryExit || s.stage == generic_effect::State::PreExit));
#endif
#else
            Require(s.params == generic_sdk_param_count);
#endif
#endif
        } else Require(!s.global && !s.parameters && !s.sequences && !s.renders && !s.smart_renders);
    }

#ifdef AEHL_GENERIC_PROJECT
#include "GenericProjectBackend.inc"
#endif
    void BeginGeneric(std::int32_t marker, std::int32_t count, std::int64_t revision, const std::string& request) {
        DiagnosticStage("generic-selection");
        generic_key_ = marker;
        generic_count_ = count;
        generic_request_ = request;
        const auto& s = generic_selection;
        Require(ObservationAllowed() && BlankProjectRevision() == revision);
        DiagnosticStage("generic-source");
        Require(generic_source_.Capture(s) && std::strcmp(s.match, calibration_match));
#ifdef AEHL_GENERIC_RUNTIME
        const auto& generic_original = candidate_->Original();
        Require(generic_auto || revision == pick_revision_);
#else
        Require(generic_source_.binary == calibration_guest_module && !std::strcmp(s.match, calibration_guest_match) &&
                !std::strcmp(s.sha256, calibration_guest_sha256) && !std::strcmp(s.version, calibration_guest_version));
#endif
        GenericEvidence("generic-before", false);
        DiagnosticStage("generic-picker");
        const auto program = std::string("(\n") + effect_picker + "\n)([{name:" + startup_queue::Quote(s.name) +
            ",match:" + startup_queue::Quote(s.match) + ",version:" + startup_queue::Quote(s.version) +
            ",sha256:" + startup_queue::Quote(s.sha256) + ",source:" + startup_queue::Quote(generic_original) +
            ",bundle:" + startup_queue::Quote(generic_source_.bundle.string()) +
            ",binary:" + startup_queue::Quote(generic_source_.binary.string()) +
#ifdef AEHL_CLASS_CATALOG
            ",slot:" + std::to_string(slotset_index) + ",flags:" + std::to_string(s.flags) +
            ",flags2:" + std::to_string(s.flags2) +
#endif
            "}]," +
#ifdef AEHL_PICK_RENDER
            std::to_string(deadline_) + ",undefined,true,undefined,true)";
#elif defined(AEHL_GENERIC_RUNTIME)
            std::to_string(deadline_) + (generic_auto ? ",0)" : ",undefined,true)");
#else
            std::to_string(deadline_) + (generic_auto ? ",0)" : ")");
#endif
        const auto response = Script(program);
        DiagnosticStage("generic-panel");
        Require(response == std::string("CONNECT|0|") + s.sha256 && ObservationAllowed());
        Save("generic-selection", response + "\n");
        const auto shell = GenericSlot();
        const auto connect = reinterpret_cast<generic_effect::Connect>(
            const_cast<void*>(shell.functions.at("_AEHL_GenericConnect")));
#ifdef AEHL_GENERIC_RUNTIME
        CheckCandidate();
#endif
#ifdef AEHL_GENERIC_UNIVERSAL
        slot_->Verify();
#endif
        DiagnosticStage("generic-recheck");
        Require(generic_source_.Check() && generic_source_.Image(false) && Read("request") == request &&
                BlankProjectRevision() == revision && cleanup_ok && ObservationAllowed());
#ifdef AEHL_REQUIRE_ABSENCE
        DiagnosticStage("excluded-connect-check");
        CheckExclusion();
        exclusion->Registry(*this);
        exclusion->Image();
        Require(BlankProjectRevision() == revision && Read("request") == request && cleanup_ok);
        CheckExclusion();
#endif
        DiagnosticStage("generic-connect");
        Save("generic-started", std::string(calibration_build) + "\n");
        Require(ObservationAllowed() && connect(&s));
        GenericEvidence("generic-connected", true);
        Require(BlankProjectRevision() == revision && ObservationAllowed());
    }
#endif
#ifdef AEHL_RSMB_MOTION
#ifdef AEHL_GENERIC_BRIDGE
    std::int32_t rsmb_key_ = 0;
    bool MotionImage() { return GenericImage(); }
#else
    // Native AE registration only. Never load RSMB or invoke mainB here.
    selected::Selection rsmb_file_;
    std::string rsmb_registry_;
    std::int32_t rsmb_key_ = 0;

    bool MotionImage() {
        DiagnosticStage("rsmb-image");
        const resident_binding::Pin pin{calibration_guest_module, Digest(calibration_guest_sha256)};
        const auto bytes = resident_binding::ReadPinned(pin);
#ifdef AEHL_NATIVE_MOTION
        const auto entry = std::string("_") + calibration_guest_entry;
        const auto uuid = calibration_guest_uuid;
#else
        const std::string entry = "_mainB";
        const auto uuid = "97ff06cd09c33072ae5f2b5b8e5985a6";
#endif
        const auto parsed = resident_binding::Parse(bytes, {entry});
        Require(Hex(std::string(parsed.uuid.begin(), parsed.uuid.end())) == uuid);
        const auto images = resident_binding::Snapshot();
        unsigned matches = 0;
        for (const auto& image : images) {
            if (image.path == pin.path) ++matches;
            else {
                Require(std::filesystem::path(image.path).filename() != std::filesystem::path(pin.path).filename());
                simplest_absence::CheckUUID(image.header, parsed.uuid);
            }
        }
        Require(matches <= 1 && images == resident_binding::Snapshot());
        if (matches) {
            const auto bound = resident_binding::Resolve(pin, {entry});
            struct stat file{};
            Require(rsmb_file_.Identify(pin.path, file) && selected::BoundSymbols(pin.path, file,
                std::array<void*, 1>{const_cast<void*>(bound.functions.at(entry))}));
        }
        Require(rsmb_file_.Unchanged(true) && ObservationAllowed());
        return matches != 0;
    }
    void MotionRegistry(bool after, std::int32_t marker, std::int32_t count) {
        DiagnosticStage("rsmb-registry");
        Require(ObservationAllowed() && count > 1 && count <= 8192 && Count() == count);
        std::set<std::int32_t> seen;
        std::int32_t key = 0, cursor = 0;
        std::string registry;
        for (int i = 0; i < count; ++i) {
            Require(ObservationAllowed());
            cursor = Next(cursor);
            Require(cursor && seen.insert(cursor).second);
            const auto match = Match(cursor);
            if (cursor == marker) Require(match == calibration_match && Name(marker) == calibration_name);
            if (match == calibration_guest_match) {
                Require(!key && cursor != marker);
                key = cursor;
            }
            registry += std::to_string(cursor) + "=" + match + '\0';
        }
        const char* terminal = nullptr;
        Require(seen.count(marker) && key > 0 && ObservationAllowed() && ExplicitEnd(cursor, &terminal) && Count() == count);
        const auto hash = resident_binding::Hash({registry.begin(), registry.end()});
        const auto digest = Hex(std::string(hash.begin(), hash.end()));
        if (after) Require(rsmb_registry_ == digest && key == rsmb_key_);
        else { rsmb_registry_ = digest; rsmb_key_ = key; }
        const bool resident = MotionImage();
        Require(!after || resident);
        Save(after ? "rsmb-after" : "rsmb-before", std::string("AEHL-RSMB-1\nbuild=") + calibration_build +
            "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
            "\nkey=" + std::to_string(key) + "\ncount=" + std::to_string(count) +
            "\ntraversed=" + std::to_string(seen.size()) + "\nterminal=" + terminal +
            "\nregistry_sha256=" + digest + "\nmatch_hex=" + Hex(calibration_guest_match) +
            "\nversion=" + calibration_guest_version + "\nsha256=" + calibration_guest_sha256 +
            "\nimage=" + (resident ? "EXACT_RESIDENT_IMAGE" : "ABSENT") + "\n");
    }
#endif
    void MotionLayer(A_long comp_id, A_long target_id, bool applied) {
        Suite<AEGP_ItemSuite9> items{kAEGPItemSuite, kAEGPItemSuiteVersion9};
        Suite<AEGP_LayerSuite9> layers{kAEGPLayerSuite, kAEGPLayerSuiteVersion9};
        const auto* i = items.value;
        const auto* l = layers.value;
        DiagnosticStage("rsmb-layer");
        Require(ObservationAllowed() && !reference_ && i->AEGP_GetFirstProjItem && i->AEGP_GetNextProjItem &&
                i->AEGP_GetItemType && i->AEGP_GetItemID && comp_.value->AEGP_GetCompFromItem &&
                l->AEGP_GetCompLayerByIndex &&
                l->AEGP_GetLayerID);
        AEGP_ItemH item = nullptr;
        Require(!i->AEGP_GetFirstProjItem(project_, &item));
        // Root, two compositions, Solids folder, two sources. Identify the
        // outer composition by its persistent ID, never by traversal order.
        for (unsigned index = 0; item && index < 6; ++index) {
            AEGP_ItemType type{};
            A_long id = 0;
            Require(!i->AEGP_GetItemType(item, &type));
            if (type == AEGP_ItemType_COMP) Require(!i->AEGP_GetItemID(item, &id));
            if (id == comp_id) {
                AEGP_CompH comp = nullptr;
                AEGP_LayerH target = nullptr;
                AEGP_LayerIDVal actual = 0;
                A_long count = -1;
                Require(!comp_.value->AEGP_GetCompFromItem(item, &comp) && comp &&
                    !l->AEGP_GetCompLayerByIndex(comp, 0, &target) && target &&
                    !l->AEGP_GetLayerID(target, &actual) && actual == target_id &&
                    !effect_.value->AEGP_GetLayerNumEffects(target, &count) && count == (applied ? 1 : 0));
                if (applied) {
                    DiagnosticStage("rsmb-effect-key");
                    Require(!effect_.value->AEGP_GetLayerEffectByIndex(plugin_id, target, 0, &reference_) &&
                            reference_ && Reverse() == rsmb_key_ && Dispose());
                }
                return;
            }
            AEGP_ItemH next = nullptr;
            Require(!i->AEGP_GetNextProjItem(project_, item, &next));
            item = next;
        }
        throw std::runtime_error("missing motion composition");
    }
#ifdef AEHL_SCENE_PAIR
    std::int64_t next_revision = 0;
    AEGP_ProjectH FreshProject() const { return project_; }
    void ExpectFresh(AEGP_ProjectH fresh) {
        Require(fresh && !project_);
        project_ = fresh;
    }
#endif
    void Motion(std::int32_t marker, std::int32_t count, std::int64_t revision, const std::string& request) {
#ifdef AEHL_GENERIC_BRIDGE
        Require(marker == generic_key_ && count == generic_count_);
        rsmb_key_ = marker;
#else
        DiagnosticStage("rsmb-pin");
#ifndef AEHL_NATIVE_MOTION
        Require(!std::strcmp(calibration_guest_match, "Smart Motion Blur 3.x") &&
                !std::strcmp(calibration_guest_version, "6.4.1") &&
                !std::strcmp(calibration_guest_sha256, "2d675b53129872a37c8e86a702f807bdd8c87003443f31d1beeb100ba0ca4ed2"));
#endif
        rsmb_file_.Pin(calibration_guest_module, false);
        MotionRegistry(false, marker, count);
#endif
        Require(Read("request") == request && Consume() && BlankProjectRevision() == revision &&
                ObservationAllowed() && BeforeMutation() && PrepareColor() && ObservationAllowed());
        const auto initial = Script("String(app.project.revision)");
        const auto current = std::stoll(initial);
        Require(initial == std::to_string(current) && current >= revision);
        revision = current;
        std::string ids;
#if defined(AEHL_GENERIC_UNIVERSAL) || defined(AEHL_NATIVE_MOTION)
        int scene_params = -1;
#elif defined(AEHL_GENERIC_BRIDGE)
        constexpr auto scene_params = generic_parameter_count;
#endif
#ifdef AEHL_EXTENDED_SCENE
#ifdef AEHL_SCENE_PAIR
        const bool glow = pair_scene == 2;
        const auto scene_control = SceneControl();
#else
        const auto scene_control = calibration_control;
#ifdef AEHL_PICK_RENDER
        constexpr bool glow = false;
#elif defined(AEHL_GENERIC_SLOTSET)
        const bool glow = slotset_index == 2;
#elif defined(AEHL_SCENE_GLOW)
        constexpr bool glow = true;
#else
        constexpr bool glow = false;
#endif
#endif
#ifdef AEHL_PICK_RENDER
        const auto scene = generic_motion::Picked;
#elif defined(AEHL_REQUIRE_ABSENCE) && !defined(AEHL_SCENE_PAIR)
        Require(glow);
        const auto scene = generic_motion::IsolatedGlow;
#else
        const auto scene = glow ? generic_motion::Glow : generic_motion::Retime;
#endif
#endif
        const auto run = [&](const std::string& state) {
#ifdef AEHL_GENERIC_BRIDGE
#ifdef AEHL_EXTENDED_SCENE
            const auto program = scene(calibration_fixture, scene_control, deadline_,
#elif defined(AEHL_GENERIC_UNIVERSAL)
            const auto program = generic_motion::Script(calibration_fixture, calibration_control, deadline_,
#else
            const auto program = motion_scene::Script(calibration_fixture, calibration_control, deadline_,
#endif
                revision, state, generic_selection.version, generic_selection.sha256, ids,
                calibration_match, scene_params);
            Require(cleanup_ok && NonOCIO() && Read("request") == request &&
                    generic_source_.Check() && ObservationAllowed());
#else
#ifdef AEHL_NATIVE_MOTION
#ifdef AEHL_EXTENDED_SCENE
            const auto program = scene(calibration_fixture, scene_control, deadline_,
#else
            const auto program = motion_scene::Script(calibration_fixture, calibration_control, deadline_,
#endif
                revision, state, calibration_guest_version, calibration_guest_sha256, ids,
                calibration_guest_match, scene_params);
#else
            const auto program = rsmb_motion::Script(calibration_fixture, calibration_control, deadline_,
                revision, state, calibration_guest_version, calibration_guest_sha256, ids);
#endif
            Require(cleanup_ok && NonOCIO() && Read("request") == request &&
                    rsmb_file_.Unchanged(true) && ObservationAllowed());
#endif
            return Script(program);
        };
#ifdef AEHL_EXTENDED_SCENE
#ifdef AEHL_PICK_RENDER
        for (const std::string state : {"OFF", "ON", "REPEAT"}) {
            const bool applied = state != "OFF";
            const bool first = state == "ON";
#else
        const std::vector<std::string> states = glow
            ? std::vector<std::string>{"OFF", "CLIPPED", "EXPANDED"}
            : std::vector<std::string>{"OFF_A", "OFF_B", "OFF_C", "FULL_A", "FULL_B", "FULL_C",
                                       "A", "B", "C", "CHANGE", "RESTORE"};
        for (const auto& state : states) {
            const bool applied = state.rfind("OFF", 0) != 0;
            const bool first = state == (glow ? "CLIPPED" : "FULL_A");
#endif
#else
        for (const std::string state : {"OFF_A", "OFF_B", "A", "B"
#if defined(AEHL_GENERIC_UNIVERSAL) || defined(AEHL_NATIVE_MOTION)
                                       , "CHANGE", "RESTORE"
#endif
                                       }) {
            const bool applied = state != "OFF_A" && state != "OFF_B";
#endif
            const auto id = std::string(calibration_build).substr(41) + "-" + state;
#ifdef AEHL_GENERIC_BRIDGE
            Require(MotionImage());
            const auto before = GenericCounter();
#else
#ifdef AEHL_EXTENDED_SCENE
            if (first) MotionImage();
#else
            if (state == "A") MotionImage();
#endif
#endif
            Save(("started-" + state).c_str(), id + "\n");
            const auto response = run(state);
            DiagnosticStage("rsmb-response");
            Save(("response-" + state).c_str(), response);
            Require(response.rfind("AEHL-CAL-QUEUE-1\nstatus=DONE\n", 0) == 0 && ObservationAllowed());
            const auto line = startup_queue::ReferenceRevisionLine(response, revision);
            std::string actual;
#ifdef AEHL_EXTENDED_SCENE
            std::vector<std::string> labels{"comp_id=", "target_id=", "source_id=", "square_id="};
            if (!glow) labels.push_back("background_id=");
            for (const auto& label : labels)
#else
            for (const std::string label : {"comp_id=", "target_id=", "source_id=", "square_id=", "background_id="})
#endif
                actual += label + std::to_string(MotionId(response, label)) + "|";
            if (ids.empty()) ids = actual;
            Require(actual == ids && (!applied || MotionImage()));
#if defined(AEHL_GENERIC_UNIVERSAL) || defined(AEHL_NATIVE_MOTION)
            if (applied) {
                DiagnosticStage("motion-parameters");
#ifdef AEHL_PICK_RENDER
                // AE exposes zero JSX controls for some valid effects.
                const auto n = response.find("\nparameters=0\n") != std::string::npos
                    ? 0 : MotionId(response, "parameters=");
                const auto label = response.find("\nparameters=");
                Require(response.find("\nparameters=", label+1) == response.npos &&
                        n <= 1024 && (first ? scene_params == -1 : n == scene_params));
#else
                const auto n = MotionId(response, "parameters=");
#ifdef AEHL_EXTENDED_SCENE
                Require(n >= 4 && n <= 1024 && (first ? scene_params == -1 : n == scene_params));
#else
                Require(n <= 1024 && (state == "A" || n == scene_params));
#endif
#endif
                scene_params = n;
            }
#endif
#ifdef AEHL_GENERIC_BRIDGE
            DiagnosticStage("generic-render-count");
            const auto after = GenericCounter();
#ifdef AEHL_PICK_RENDER
            Require(!applied ? after == before : state == "REPEAT" ? after >= before : after > before);
#else
            Require(!applied ? after == before : state == "RESTORE" ? after >= before : after > before);
#endif
#endif
            MotionLayer(MotionId(response, "comp_id="), MotionId(response, "target_id="), applied);
            Require(cleanup_ok && ObservationAllowed());
            Save(("metadata-" + state).c_str(), std::string("AEHL-REFERENCE-1\nbuild=") + calibration_build +
                "\nkey=" + std::to_string(rsmb_key_) + "\nstate=" + state + "\nrequest=" + id +
#ifdef AEHL_GENERIC_BRIDGE
                "\ncounter_before=" + std::to_string(before) + "\ncounter_after=" + std::to_string(after) +
#else
                "\ncounter_before=NA\ncounter_after=NA" +
#endif
                "\nworking_space=NONE\nrevision_before=" +
                std::to_string(revision) + "\nrevision=" + line);
            revision = std::stoll(line);
        }
#ifdef AEHL_GENERIC_BRIDGE
        GenericEvidence("generic-after", true);
#else
        MotionRegistry(true, marker, count);
#endif
        const auto checked = run("CHECK");
        DiagnosticStage("rsmb-check");
#ifdef AEHL_EXTENDED_SCENE
        if (checked != "OK") Save("response-CHECK", checked);
#endif
        Require(checked == "OK" && cleanup_ok && ObservationAllowed());
        DiagnosticStage("rsmb-save");
#ifdef AEHL_SCENE_PAIR
        const auto path = scene_control + "/" + SavedProject::name;
#else
        const auto path = std::string(calibration_control) + "/" + SavedProject::name;
#endif
        startup_queue::Quote(path);
        std::vector<A_UTF16Char> wide(path.begin(), path.end());
        wide.push_back(0);
        Require(project_suite_.value->AEGP_SaveProjectAs && !Exists(SavedProject::name) &&
                ObservationAllowed() && !project_suite_.value->AEGP_SaveProjectAs(project_, wide.data()));
        GuardProject();
        SavedProject saved;
        const auto hash = saved.Hash();
        const auto before = revision;
        const auto text = Script("String(app.project.revision)");
        revision = std::stoll(text);
        Require(revision >= before && text == std::to_string(revision));
        const auto final_check = run("FINAL");
        DiagnosticStage("rsmb-final");
#ifdef AEHL_EXTENDED_SCENE
        if (final_check != "OK") Save("response-FINAL", final_check);
#endif
        Require(final_check == "OK");
        GuardProject();
        Require(cleanup_ok && ObservationAllowed() && saved.Hash() == hash);
        Save("rsmb-saved", std::string("AEHL-RSMB-SAVED-1\nbuild=") + calibration_build +
            "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
            "\nkey=" + std::to_string(rsmb_key_) + "\nproject_sha256=" + hash +
            "\nrevision_before=" + std::to_string(before) + "\nrevision=" + text + "\n");
        Save("cleanup-safe", std::string("AEHL-CAL-CLEANUP-1\nbuild=") + calibration_build +
            "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
            "\nAEHL-CAL-OWNED-1\n" + std::to_string(revision) + "\n");
#ifdef AEHL_SCENE_PAIR
        if (pair_scene == 1) {
            DiagnosticStage("pair-close-check");
            Require(project_suite_.value->AEGP_NewProject && !reference_ && cleanup_ok &&
                    ObservationAllowed() && Read("request") == request && saved.Hash() == hash);
#ifdef AEHL_GENERIC_SLOTSET
            CheckCandidate();
            slot_->Verify();
            Require(generic_source_.Check() && MotionImage());
#else
            Require(MotionImage());
#endif
            Require(run("FINAL") == "OK" && Script("String(app.project.revision)") == text);
            GuardProject();
            DiagnosticStage("pair-new-project");
            Require(cleanup_ok && saved.Hash() == hash && Read("request") == request && ObservationAllowed());
            AEGP_ProjectH fresh = nullptr;
            root_ = nullptr;
            diagnostic_host_error = project_suite_.value->AEGP_NewProject(&fresh);
            diagnostic_host_error_known = true;
            Require(!diagnostic_host_error && fresh);
            project_ = fresh;
            next_revision = BlankProjectRevision();
            Require(next_revision > 0 && saved.Hash() == hash && cleanup_ok && ObservationAllowed());
            Save("pair-transition", std::string("AEHL-PAIR-TRANSITION-1\nbuild=") + calibration_build +
                "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
                "\nproject_sha256=" + hash + "\nrevision_before=" + text +
                "\nrevision_after=" + std::to_string(next_revision) + "\n");
        }
#endif
    }
    static A_long MotionId(const std::string& response, const std::string& label) {
        const auto pos = response.find("\n" + label);
        Require(pos != response.npos && response.find("\n" + label, pos + 1) == response.npos);
        const auto start = pos + 1 + label.size(), end = response.find('\n', start);
        Require(end != response.npos && end > start && end - start <= 10 && response[start] != '0' &&
                response.find_first_not_of("0123456789", start) == end);
        const auto id = std::stoll(response.substr(start, end - start));
        Require(id > 0 && id <= INT32_MAX);
        return static_cast<A_long>(id);
    }
#endif
    bool Apply(std::int32_t key) {
#ifdef AEHL_GENERIC_BRIDGE
        Require(key == generic_key_ && GenericImage() && GenericCounter() == 0);
#elif defined(AEHL_SIMPLEST_HOT)
        Require(key == bridge_key_ && SampleCounter(true) == 0);
        CheckHotFiles();
#elif defined(AEHL_MARKER_BRIDGE) || defined(AEHL_SAMPLE_REFERENCE)
        ObserveBridge(key, false);
#endif
#ifdef AEHL_SIMPLEST_BRIDGE
        if (!OperationAllowed()) return false;
        const auto error = effect_.value->AEGP_ApplyEffect(plugin_id, layer_, key, &reference_);
        if (error || !reference_) SampleCheck{"APPLY", "apply-effect", error}.Refusal(key);
        return !error && reference_;
#else
        return OperationAllowed() &&
        effect_.value->AEGP_ApplyEffect(plugin_id, layer_, key, &reference_) == 0 && reference_;
#endif
    }
    bool VerifyBuild() {
        if (!OperationAllowed()) return false;
#ifdef AEHL_GENERIC_BRIDGE
        return GenericImage();
#elif defined(AEHL_SAMPLE_REFERENCE)
        DiagnosticStage("applied-guest-image");
        CheckGuestImage(true);
        return true;
#else
        startup_marker::Identity identity; const A_Time time{0, 1};
        if (effect_.value->AEGP_EffectCallGeneric(plugin_id, reference_, &time,
                PF_Cmd_COMPLETELY_GENERAL, &identity) != 0 ||
            strnlen(identity.build, sizeof(identity.build)) == sizeof(identity.build) ||
            std::strcmp(identity.build, effect_build) != 0 || identity.seed != calibration_seed) return false;
#ifdef AEHL_REFERENCE_QUEUE
        if (identity.effect_version != 0x8001) return false;
        Save("effect-version", std::to_string(identity.effect_version) + "\n");
#endif
        Save("marker-identity", std::string("AEHL-MARKER-IDENTITY-1\nbuild=") + identity.build +
             "\nseed=" + std::to_string(identity.seed) + "\nrender_calls=" +
             std::to_string(identity.render_calls) + "\n"); return true;
#endif
    }
    std::int32_t Reverse() { AEGP_InstalledEffectKey value = 0;
        Require(OperationAllowed());
        Require(effect_.value->AEGP_GetInstalledKeyFromLayerEffect(reference_, &value) == 0); return value; }
    bool Allowed() { return OperationAllowed(); }
    AEGP_LayerH Layer() const { return layer_; }
    std::string OwnedSnapshot(bool complete, bool queue_done=false, bool verify_gain=false) {
        Require(SameProject() && NonOCIO());
        const auto script = std::string(R"JS((function () {
            var p=app.project, c=null, f=null, folders=0;
            var n=')JS") + calibration_fixture + "', m='" + calibration_match + "', complete=" +
            (complete ? "true" : "false") + ", queueDone=" + (queue_done ? "true" : "false") +
            ", saved=" + startup_queue::Quote(saved_project_) + ", verifyGain=" + (verify_gain ? "true" : "false") +
            ", output=" + startup_queue::Quote(std::string(calibration_control)+"/queue-output/control[#####].png") + R"JS(;
            if (!p || (saved ? (!p.file || p.file.fsName!==new File(saved).fsName) : p.file!==null) ||
                (complete ? p.bitsPerChannel!==8 :
                (p.bitsPerChannel!==8 && p.bitsPerChannel!==16 && p.bitsPerChannel!==32)) ||
                (p.workingSpace!=='' && p.workingSpace!=='None') ||
                p.linearBlending!==false || p.linearizeWorkingSpace!==false ||
                p.renderQueue.numItems!==(queueDone?1:0) || p.renderQueue.rendering!==false ||
                p.numItems>3) return 'REFUSED';
            for (var i=1;i<=p.numItems;i++) {
                var x=p.item(i);
                if (x instanceof CompItem && x.name===n && !c && x.width===64 && x.height===48 &&
                    x.frameRate===24 && x.duration===1 && x.pixelAspect===1 && x.numLayers<=1) c=x;
                else if (x instanceof FootageItem && x.name===n && !f && x.width===64 && x.height===48) f=x;
                else if (x instanceof FolderItem && x.parentFolder===p.rootFolder && x.numItems===1 &&
                    x.item(1) instanceof FootageItem && x.item(1).name===n) folders++;
                else return 'REFUSED';
            }
            if (folders>1 || (complete && (!c || !f || c.numLayers!==1))) return 'REFUSED';
            if (c && c.numLayers===1) {
                var l=c.layer(1), effects=l.property('ADBE Effect Parade');
                if (!f || l.source!==f || l.name!==n || effects.numProperties>1 ||
                    (complete && effects.numProperties!==1) ||
                    (effects.numProperties===1 && effects.property(1).matchName!==m)) return 'REFUSED';
                if (verifyGain) {
                    var e=effects.property(1), g=e.property(1);
                    if (!e.enabled || !g || g.propertyValueType!==PropertyValueType.OneD || g.numKeys!==0 ||
                        g.expressionEnabled || g.value!==60) return 'REFUSED';
                }
            } else if (f) return 'REFUSED';
            if(queueDone) {
                var q=p.renderQueue.item(1);
                if(!complete || !c || q.comp!==c || q.status!==RQItemStatus.DONE ||
                    q.timeSpanStart!==1/24 || q.timeSpanDuration!==1/24 || q.numOutputModules!==1)
                    return 'REFUSED';
                var om=q.outputModule(1);
                if(om.postRenderAction!==PostRenderAction.NONE || om.file.fsName!==new File(output).fsName)
                    return 'REFUSED';
            }
            return 'AEHL-CAL-OWNED-1\n'+p.revision+'\n';
        })())JS";
        const auto text=Script(script);
        Require(text.rfind("AEHL-CAL-OWNED-1\n",0)==0 && SameProject());
        return text;
    }
    bool CleanupSafe(bool queue_done=false) noexcept {
        try {
#ifdef AEHL_REFERENCE_QUEUE
            const auto text=OwnedSnapshot(queue_done,false); // all three DONE items removed
#else
            const auto text=OwnedSnapshot(queue_done,queue_done);
#endif
            Require(!queue_done || (!queue_snapshot_.empty() && text==queue_snapshot_));
            Save("cleanup-safe", std::string("AEHL-CAL-CLEANUP-1\nbuild=")+calibration_build+
                "\npid="+std::to_string(getpid())+"\nbirth="+std::to_string(Birth())+"\n"+text);
            return true;
        } catch (...) { return false; }
    }
    bool ObservationSafe(std::int64_t revision) noexcept {
        try {
            Require(OperationAllowed() && revision > 0 && BlankProjectRevision() == revision);
            Save("cleanup-safe", std::string("AEHL-CAL-CLEANUP-1\nbuild=") + calibration_build +
                "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
                "\nAEHL-CAL-OWNED-1\n" + std::to_string(revision) + "\n");
            return true;
        } catch (...) { return false; }
    }
    std::uint64_t MarkerCounter(std::int32_t key) {
        Require(OperationAllowed() && !reference_);
        A_long count=0; Require(effect_.value->AEGP_GetLayerNumEffects(layer_, &count)==0 && count==1);
        Require(effect_.value->AEGP_GetLayerEffectByIndex(plugin_id, layer_, 0, &reference_)==0 && reference_);
        startup_marker::Identity identity; const A_Time time{1,24};
        Require(Reverse()==key && effect_.value->AEGP_EffectCallGeneric(plugin_id,reference_,&time,
            PF_Cmd_COMPLETELY_GENERAL,&identity)==0 &&
            strnlen(identity.build,sizeof(identity.build))<sizeof(identity.build) &&
            std::strcmp(identity.build,effect_build)==0 && identity.seed==calibration_seed);
#ifdef AEHL_REFERENCE_QUEUE
        Require(identity.effect_version == 0x8001);
#endif
        Require(Dispose()); return identity.render_calls;
    }
    bool Dispose() { auto ref = reference_; reference_ = nullptr;
        const bool okay = ref && effect_.value->AEGP_DisposeEffect(ref) == 0;
        if (!okay) cleanup_ok = false;
        return okay; }
#ifdef AEHL_PARAMETER_BRIDGE
    struct SampleCheck {
        const char* phase = "BEFORE_SAVE";
        const char* reason = "project-changed";
        A_Err code = 0;
        void Test(bool condition, const char* label) {
            reason = label;
            Require(condition);
        }
        void SDK(A_Err error, const char* label) {
            code = error;
            Test(!error, label);
        }
        void Refusal(std::int32_t key) const noexcept {
            try {
                Save(profile.refusal, std::string(profile.refusal_header) + "\nbuild=" + calibration_build +
                     "\nkey=" + std::to_string(key) + "\nphase=" + phase + "\nreason=" + reason +
                     "\ncode=" + std::to_string(code) + "\n");
            } catch (...) {} // Diagnostics cannot replace the refusal or change recovery.
        }
    };

    gain_snapshot::Snapshot SampleSnapshot(SampleCheck& check, const std::string& ids = {}) {
        check.Test(OperationAllowed() && NonOCIO(), "project-changed");
        check.reason = "script";
        const auto text = Script(gain_snapshot::Script(calibration_fixture, calibration_match, saved_project_));
        check.Test(OperationAllowed() && cleanup_ok, "project-changed");
        for (auto label : {"gain", "opacity", "transform", "solid", "queue", "objects", "project-changed", "snapshot"})
            if (text == std::string("REFUSED:") + label) check.Test(false, label);
        check.reason = "snapshot";
        try { return gain_snapshot::Parse(text, ids); }
        catch (const std::invalid_argument& error) {
            if (!std::strcmp(error.what(), "objects")) check.reason = "objects";
            if (!std::strcmp(error.what(), "revision")) check.reason = "revision";
            throw;
        }
    }

    // The script has required exactly one owned composition. Like SceneLayer,
    // stop at that composition. Never ask for a successor to the last item
    // just to prove uniqueness again. Only needed after all old handles expire.
    AEGP_LayerH ReopenedLayer(SampleCheck& check) {
        check.reason = "item-suite";
        Suite<AEGP_ItemSuite9> items{kAEGPItemSuite, kAEGPItemSuiteVersion9};
        check.reason = "layer-suite";
        Suite<AEGP_LayerSuite9> layers{kAEGPLayerSuite, kAEGPLayerSuiteVersion9};
        const auto* i = items.value;
        const auto* l = layers.value;
        check.Test(i->AEGP_GetFirstProjItem && i->AEGP_GetNextProjItem && i->AEGP_GetItemType &&
                   l->AEGP_GetCompLayerByIndex && comp_.value->AEGP_GetCompFromItem, "required-api");
        AEGP_ItemH item = nullptr;
        check.SDK(i->AEGP_GetFirstProjItem(project_, &item), "first-item");
        // Root, optional Solids folder, up to two solids and one composition.
        constexpr unsigned item_limit =
#ifdef AEHL_SIMPLEST_PROJECT
            5;
#else
            4;
#endif
        for (unsigned n = 0; item && n < item_limit; ++n) {
            AEGP_ItemType type{};
            check.SDK(i->AEGP_GetItemType(item, &type), "item-type");
            if (type == AEGP_ItemType_COMP) {
                AEGP_CompH comp = nullptr;
                AEGP_LayerH layer = nullptr;
                check.SDK(comp_.value->AEGP_GetCompFromItem(item, &comp), "composition");
                check.Test(comp, "composition");
                check.SDK(l->AEGP_GetCompLayerByIndex(comp, 0, &layer), "layer");
                check.Test(layer, "layer");
                return layer;
            }
            AEGP_ItemH next = nullptr;
            check.SDK(i->AEGP_GetNextProjItem(project_, item, &next), "next-item");
            item = next;
        }
        check.reason = "composition";
        throw std::runtime_error("missing composition");
    }

    void CheckSampleKey(SampleCheck& check, AEGP_LayerH layer, std::int32_t key) {
        check.Test(cleanup_ok && ObservationAllowed(), "project-changed");
        check.Test(layer && !reference_, "layer-reference");
        A_long count = 0;
        check.SDK(effect_.value->AEGP_GetLayerNumEffects(layer, &count), "effect-count");
        check.Test(count == 1, "effect-count");
        check.SDK(effect_.value->AEGP_GetLayerEffectByIndex(plugin_id, layer, 0, &reference_), "layer-reference");
        check.Test(reference_, "layer-reference");
        AEGP_InstalledEffectKey actual = 0;
        check.SDK(effect_.value->AEGP_GetInstalledKeyFromLayerEffect(reference_, &actual), "layer-key");
        check.Test(actual == key, "layer-key");
        check.Test(Dispose(), "dispose");
    }

    void SaveAndReopen(std::int32_t key) {
        SampleCheck check;
        try { SaveAndReopen(key, check); }
        catch (...) { check.Refusal(key); throw; }
    }
    void SaveAndReopen(std::int32_t key, SampleCheck& check) {
        const auto* p = project_suite_.value;
        check.Test(!reference_, "layer-reference");
        check.Test(cleanup_ok && OperationAllowed(), "project-changed");
        check.Test(p->AEGP_SaveProjectAs && p->AEGP_NewProject && p->AEGP_OpenProjectFromPath, "required-api");
        check.reason = "path";
        const auto path = std::string(calibration_control) + "/" + profile.file;
        startup_queue::Quote(path);
        std::vector<A_UTF16Char> wide(path.begin(), path.end());
        wide.push_back(0);
        // Before saving, the original layer is still valid. Read all persistent
        // IDs from the very same project snapshot that verifies the solid and its parameter.
        CheckSampleKey(check, layer_, key);
        const auto before = SampleSnapshot(check);
        check.Test("AEHL-CAL-OWNED-1\n" + before.revision + "\n" == queue_snapshot_, "revision");
        check.reason = "path";
        check.Test(!Exists(profile.file), "path");
        check.Test(cleanup_ok && OperationAllowed(), "project-changed");
        check.phase = "SAVE";
        check.SDK(p->AEGP_SaveProjectAs(project_, wide.data()), "save-project");
        check.phase = "AFTER_SAVE";
        check.Test(OperationAllowed(), "project-changed");
        saved_project_ = path;
        check.reason = "saved-file";
        SavedProject saved;
        const auto hash = saved.Hash();
        const auto snapshot = SampleSnapshot(check, before.ids);
        check.reason = "project-clean";
        GuardProject(); // Same sole project, now clean. Never close unsaved work.
        check.reason = "saved-file";
        check.Test(saved.Hash() == hash, "saved-file");
        check.Test(SampleSnapshot(check, before.ids).revision == snapshot.revision, "revision");
        check.reason = "project-clean";
        GuardProject();

        fixture_ = nullptr; root_ = nullptr; layer_ = nullptr;
        AEGP_ProjectH fresh = nullptr;
        check.phase = "BLANK";
        check.Test(cleanup_ok && OperationAllowed(), "project-changed");
        check.SDK(p->AEGP_NewProject(&fresh), "new-project");
        check.Test(fresh, "new-project");
        project_ = fresh;
        check.reason = "blank-project";
        const auto revision = BlankProjectRevision();
        check.reason = "saved-file";
        check.Test(saved.Hash() == hash, "saved-file");
        check.reason = "blank-project";
        check.Test(revision > 0 && OperationAllowed() && BlankProjectRevision() == revision, "blank-project");
        check.phase = "OPEN";
        AEGP_ProjectH opened = nullptr;
        check.Test(cleanup_ok && OperationAllowed(), "project-changed");
        check.SDK(p->AEGP_OpenProjectFromPath(wide.data(), &opened), "open-project");
        check.Test(opened, "open-project");
        project_ = opened;
        check.phase = "AFTER_OPEN";
        check.reason = "project-clean";
        GuardProject();
        check.reason = "saved-file";
        check.Test(saved.Hash() == hash, "saved-file");
        const auto reopened = SampleSnapshot(check, before.ids);
        CheckSampleKey(check, ReopenedLayer(check), key);
        check.Test(SampleSnapshot(check, before.ids).revision == reopened.revision, "revision");
        queue_snapshot_ = "AEHL-CAL-OWNED-1\n" + reopened.revision + "\n";
        check.reason = "counter";
        SampleCounter(true);
        check.reason = "journal";
        Save(profile.objects, std::string(profile.objects_header) + "\nbefore=" + before.ids + "\nafter=" + reopened.ids +
             "\nkey=" + std::to_string(key) + "\npath_hex=" + Hex(path) + "\n");
        Save(profile.reopen, std::string(profile.reopen_header) + "\nbuild=" + calibration_build +
             "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
             "\nkey=" + std::to_string(key) + "\nproject_sha256=" + hash + "\nblank=YES\n" + profile.controls + "\nrevision_before=" +
             before.revision + "\nrevision_after=" + reopened.revision + "\n");
    }
#endif
    bool QueueControl(std::int32_t key, std::uint64_t deadline) {
#ifdef AEHL_REFERENCE_QUEUE
        Require(OperationAllowed());
#if !defined(AEHL_SAMPLE_REFERENCE) || defined(AEHL_PARAMETER_BRIDGE) || defined(AEHL_GENERIC_BRIDGE)
        std::uint64_t previous = 0;
#endif
        queue_snapshot_ = OwnedSnapshot(true);
        const std::string run = std::string(calibration_build).substr(41);
        for (const std::string state : {"A", "B",
#ifdef AEHL_PARAMETER_BRIDGE
                                        "REOPEN",
#endif
                                        "OFF"}) {
            const int step = state == "A" ? 1 : state == "B" ? 2 : state == "OFF" ? 3 : 4;
#ifdef AEHL_PARAMETER_BRIDGE
            if (step == 4) SaveAndReopen(key);
            DiagnosticStage("queue-counter-before");
            const auto before = SampleCounter(true);
#ifdef AEHL_SIMPLEST_BRIDGE
            if (before != previous) SampleCheck{state.c_str(), "counter-discontinuity"}.Refusal(key);
            Require(before == previous);
#else
            Require(step == 1 || before == previous);
#endif
#elif defined(AEHL_GENERIC_BRIDGE)
            const auto before = GenericCounter();
            Require(before == previous);
#elif !defined(AEHL_SAMPLE_REFERENCE)
            const auto before = MarkerCounter(key);
            Require(step == 1 || before == previous);
#endif
            Require(OwnedSnapshot(true) == queue_snapshot_);
            const auto revision = std::stoll(queue_snapshot_.substr(std::strlen("AEHL-CAL-OWNED-1\n")));
            Require(queue_snapshot_ == "AEHL-CAL-OWNED-1\n" + std::to_string(revision) + "\n");
#ifdef AEHL_PARAMETER_BRIDGE
            DiagnosticStage("queue-program");
            const auto program = gain_snapshot::QueueScript(startup_queue::Script(calibration_fixture, calibration_match,
                std::string(calibration_control) + "/queue-" + state, deadline, revision, step,
#ifdef AEHL_SIMPLEST_BRIDGE
                false, false, saved_project_, true));
#else
                false, true, saved_project_));
#endif
#else
            const auto program = startup_queue::Script(calibration_fixture, calibration_match,
                std::string(calibration_control) + "/queue-" + state, deadline, revision, step
#ifdef AEHL_SKELETON
                , false, true, saved_project_
#elif defined(AEHL_SIMPLEST)
                , false, false, {}, true
#endif
                );
#endif
            const auto request = run + "-" + state;
            Save(("started-" + state).c_str(), request + "\n");
            Require(OperationAllowed());
#ifdef AEHL_SIMPLEST_BRIDGE
            // Run the observation even when ExecuteScript throws or the queue refuses.
            RenderObservation observation{state, key};
#endif
            const auto response = Script(program);
            DiagnosticStage("queue-response");
            Save(("response-" + state).c_str(), response);
            Require(response.rfind("AEHL-CAL-QUEUE-1\nstatus=DONE\n", 0) == 0 && OperationAllowed());
            const auto revision_text = startup_queue::ReferenceRevisionLine(response, revision);
#ifdef AEHL_PARAMETER_BRIDGE
            DiagnosticStage("queue-counter-after");
            const auto after = SampleCounter(true);
            if (step == 3 ? after != before : after <= before)
                SampleCheck{step == 4 ? "REOPEN_RENDER" : state.c_str(),
                            step == 3 ? "counter-off" : after == before ? "counter-unchanged" : "counter-regressed"}.Refusal(key);
#elif defined(AEHL_GENERIC_BRIDGE)
            const auto after = GenericCounter();
#elif !defined(AEHL_SAMPLE_REFERENCE)
            const auto after = MarkerCounter(key);
#endif
#if defined(AEHL_SAMPLE_REFERENCE) && !defined(AEHL_PARAMETER_BRIDGE) && !defined(AEHL_GENERIC_BRIDGE)
            const std::string counters = "\ncounter_before=NA\ncounter_after=NA";
#else
            Require(step == 3 ? after == before : after > before);
            previous = after;
            const auto counters = "\ncounter_before=" + std::to_string(before) +
                "\ncounter_after=" + std::to_string(after);
#endif
            queue_snapshot_ = std::string("AEHL-CAL-OWNED-1\n") + revision_text;
            Require(OwnedSnapshot(true) == queue_snapshot_ && OperationAllowed());
            Save(("metadata-" + state).c_str(), std::string("AEHL-REFERENCE-1\nbuild=") + calibration_build +
                "\nkey=" + std::to_string(key) + "\nstate=" + state + "\nrequest=" + request +
#ifdef AEHL_SKELETON
                (step == 1 ? "\ngain=20" : "\ngain=60") +
#elif defined(AEHL_SIMPLEST)
                (step == 1 ? "\nopacity=20\nscene=FULL" : "\nopacity=60\nscene=SHIFT16") +
#endif
                counters + "\nworking_space=NONE\nrevision_before=" + std::to_string(revision) + "\nrevision=" + revision_text);
        }
#ifdef AEHL_GENERIC_BRIDGE
        GenericEvidence("generic-after", true);
#elif defined(AEHL_MARKER_BRIDGE) || defined(AEHL_SAMPLE_REFERENCE)
        ObserveBridge(key, true);
#endif
        return true;
#else
        Require(OperationAllowed());
        const auto before=MarkerCounter(key);
        const auto snapshot=OwnedSnapshot(true);
        const auto revision=std::stoll(snapshot.substr(std::strlen("AEHL-CAL-OWNED-1\n")));
        const auto program=startup_queue::Script(calibration_fixture,calibration_match,
            std::string(calibration_control)+"/queue-output",deadline,revision);
        Save("queue-started",std::string("AEHL-CAL-QUEUE-START-1\nbuild=")+calibration_build+
            "\nroute=SCRIPT_RENDER_QUEUE\ncounter_before="+std::to_string(before)+"\n");
        Require(OperationAllowed());
        const auto response=Script(program); Save("queue-result",response);
        Require(response.rfind("AEHL-CAL-QUEUE-1\nstatus=DONE\n",0)==0 && OperationAllowed());
        const auto revision_text=startup_queue::RevisionLine(response);
        const auto expected_snapshot=std::string("AEHL-CAL-OWNED-1\n")+revision_text;
        const auto after=MarkerCounter(key); Require(after>before);
        Require(OwnedSnapshot(true,true)==expected_snapshot);
        queue_snapshot_=expected_snapshot;
        Save("queue-metadata",std::string("AEHL-CAL-QUEUE-FRAME-1\nbuild=")+calibration_build+
            "\nkey="+std::to_string(key)+"\ncounter_before="+std::to_string(before)+
            "\ncounter_after="+std::to_string(after)+"\nworking_space=NONE\nrevision="+revision_text);
        return true;
#endif
    }
};

resident_binding::Digest Digest(const std::string& binary) {
    resident_binding::Digest digest{}; Require(binary.size()==64);
    const std::string digits="0123456789abcdef";
    for (std::size_t i=0;i<32;++i) { const auto a=digits.find(binary[i*2]), b=digits.find(binary[i*2+1]);
        Require(a<16 && b<16); digest[i]=static_cast<unsigned char>(a*16+b); }
    return digest;
}

startup_marker::StartupState ReadMarkerStartup() {
    const auto marker = resident_binding::Resolve({calibration_marker_module, Digest(calibration_marker_sha256)},
        {"_AEHL_MarkerBuildIdentity", "_AEHL_MarkerStartupState"});
    using Build = const char* (*)();
    Require(std::strcmp(reinterpret_cast<Build>(const_cast<void*>(
        marker.functions.at("_AEHL_MarkerBuildIdentity")))(), calibration_build) == 0);
    startup_marker::StartupState state;
    Require(reinterpret_cast<startup_marker::ReadStartupState>(const_cast<void*>(
        marker.functions.at("_AEHL_MarkerStartupState")))(&state));
    Require(strnlen(state.registration_name, sizeof(state.registration_name)) < sizeof(state.registration_name) &&
            strnlen(state.registration_match, sizeof(state.registration_match)) < sizeof(state.registration_match) &&
            strnlen(state.host_name, sizeof(state.host_name)) < sizeof(state.host_name) &&
            strnlen(state.host_version, sizeof(state.host_version)) < sizeof(state.host_version));
    return state;
}
// Optional diagnostic of our exact already-resident marker only. Never loads
// a module or calls its registration/EffectMain. Failure does not change the
// original refusal or resource cleanup outcome.
void ObserveMarkerStartup(const char* leaf = "marker-startup") noexcept {
    try {
    std::string text = std::string("AEHL-CAL-MARKER-STARTUP-1\nbuild=") + calibration_build +
        "\nsampling=INDEPENDENT_COUNTERS_NOT_LIFETIME_PROOF\n";
    try {
        const auto state = ReadMarkerStartup();
        text += "binding=EXACT_OWN_RESIDENT_IMAGE\nregistration_started=" + std::to_string(state.registration_started) +
            "\nregistration_completed=" + std::to_string(state.registration_completed) +
            "\nlast_callback_result=" + std::to_string(state.last_callback_result) +
            "\nglobal_setup_calls=" + std::to_string(state.global_setup_calls) +
            "\nparameter_setup_calls=" + std::to_string(state.parameter_setup_calls) +
            "\ncallback_address=" + std::to_string(state.callback_address) +
            "\nregistration_on_main=" + std::to_string(state.registration_on_main) +
            "\nmetadata_entry_present=" + std::to_string(state.metadata_entry_present) +
            "\nmetadata_argument_scope=" + (state.metadata_entry_present ? std::string("CALLBACK_ARRAYS") : std::string("CONFIGURED_ONLY")) +
            "\ncontext_ready=" + std::to_string(state.context_ready) +
            "\nhost_name_status=" + std::to_string(state.host_name_status) +
            "\nhost_version_status=" + std::to_string(state.host_version_status) +
            "\nhost_name_hex=" + Hex(state.host_name) +
            "\nhost_version_hex=" + Hex(state.host_version) +
            "\nregistration_name_hex=" + Hex(state.registration_name) +
            "\nregistration_match_hex=" + Hex(state.registration_match) +
            "\narguments_equal_config=" + (std::string(state.registration_name)==calibration_name &&
                std::string(state.registration_match)==calibration_match ? "YES" : "NO") + "\n";
        if (!std::strcmp(leaf, "marker-startup"))
            DescribeProvider("provider-registration", static_cast<std::uintptr_t>(state.callback_address));
    } catch (...) { text += "binding=UNKNOWN\n"; }
    Save(leaf, text);
    } catch (...) {}
}
// Existing main-thread operations only; missing facts do not alter acceptance.
void FrameBoundary(unsigned stage) noexcept {
    if (stage > 31) return;
    try { Save(("frame-boundary-" + std::to_string(stage)).c_str(),
        std::string("AEHL-CAL-FRAME-BOUNDARY-1\nbuild=") + calibration_build +
        "\nstage=" + std::to_string(stage) + "\nmonotonic_ms=" +
        std::to_string(MonotonicMillis()) + "\n"); } catch (...) {}
}
void FrameSDKBoundary(unsigned stage) noexcept {
    if (stage > 17) return;
    try { Save(("frame-sdk-" + std::to_string(stage)).c_str(),
        std::string("AEHL-CAL-FRAME-SDK-1\nbuild=") + calibration_build +
        "\nstage=" + std::to_string(stage) + "\nmonotonic_ms=" +
        std::to_string(MonotonicMillis()) + "\n"); } catch (...) {}
}
struct PendingFrame {
    std::unique_ptr<Backend> backend;
    Suite<AEGP_LayerRenderOptionsSuite2> options{kAEGPLayerRenderOptionsSuite,kAEGPLayerRenderOptionsSuiteVersion2};
    Suite<AEGP_RenderSuite5> render{kAEGPRenderSuite,kAEGPRenderSuiteVersion5};
    Suite<AEGP_WorldSuite3> world{kAEGPWorldSuite,kAEGPWorldSuiteVersion3};
    startup_frame::Capture capture{*options.value,*render.value,*world.value,FrameSDKBoundary};
    startup_calibration::Result result;
    std::uint64_t deadline=0, before=0;
    std::string project;
    bool canceled=false, poll_logged=false;
    PendingFrame(std::unique_ptr<Backend> b, startup_calibration::Result r, std::uint64_t d)
        : backend(std::move(b)), result(r), deadline(d) {}
    void Start() {
        Require(backend->Allowed());
        const auto marker=resident_binding::Resolve({calibration_marker_module,Digest(calibration_marker_sha256)},
            {"_EffectMain","_AEHL_MarkerBuildIdentity"});
        using Build=const char* (*)();
        Require(std::strcmp(reinterpret_cast<Build>(const_cast<void*>(
            marker.functions.at("_AEHL_MarkerBuildIdentity")))(),calibration_build)==0);
        before=backend->MarkerCounter(result.key); project=backend->OwnedSnapshot(true);
        Save("render-started", std::string("AEHL-CAL-RENDER-1\nroute=AEGP_RenderAndCheckoutLayerFrame_Async\n")+
            "build="+calibration_build+"\nbefore="+std::to_string(before)+"\ntime=1/24\n");
        std::ostringstream slots;
        slots << "AEHL-CAL-RENDER-SUITE-1\nlayer_options_version=" << kAEGPLayerRenderOptionsSuiteVersion2
              << "\nrender_version=" << kAEGPRenderSuiteVersion5 << "\nworld_version=" << kAEGPWorldSuiteVersion3
              << "\nrender_table=" << reinterpret_cast<std::uintptr_t>(render.value)
              << "\nasync=" << reinterpret_cast<std::uintptr_t>(render.value->AEGP_RenderAndCheckoutLayerFrame_Async)
              << "\nreceipt_world=" << reinterpret_cast<std::uintptr_t>(render.value->AEGP_GetReceiptWorld)
              << "\ncheckin=" << reinterpret_cast<std::uintptr_t>(render.value->AEGP_CheckinFrame) << '\n';
        Save("render-suite",slots.str());
        Require(backend->Allowed()); capture.Start(plugin_id,backend->Layer());
        Save("render-options",capture.OptionsDiagnostic());
    }
};
// A submitted context is never destroyed on timeout; late callback needs it.
// Unresolved contexts/suites remain pinned until the owned host exits.
PendingFrame* pending=nullptr;
void FrameDiagnostic(PendingFrame& frame,const char* phase) noexcept {
    try { Save("render-diagnostic",frame.capture.Diagnostic()+"observer_phase="+phase+"\n"); }
    catch (...) {} // A missing diagnostic never bypasses the original refusal/cleanup.
}
void Publish(startup_calibration::Result result, bool frame, bool safe) {
    const auto status=result.outcome==startup_calibration::Outcome::ListedApplied && frame && cleanup_ok
        ? "LISTED_APPLIED_FRAME_CAPTURED" : result.outcome==startup_calibration::Outcome::Refused
            ? "REFUSED" : "PARTIAL_UNKNOWN";
    Save("result",std::string("AEHL-CAL-RESULT-2\nbuild=")+calibration_build+"\nstatus="+status+
        "\nstage="+result.stage+"\nkey="+std::to_string(result.key)+"\ncleanup="+(cleanup_ok?"PASS":"FAIL")+
        "\ncleanup_safe="+(safe?"YES":"NO")+"\nrender="+(frame?"CAPTURED_PIXEL_CHECK_PENDING":"NOT_RUN_OR_UNKNOWN")+"\n");
}
bool PollFrame() {
    if (!pending) return false;
    auto* p=pending;
    const bool first_poll=!p->poll_logged;
    if(first_poll) {
        p->poll_logged=true;
        try { Save("render-poll",p->capture.Diagnostic()+"phase=before-allowed\n"); }
        catch (...) {} // Diagnostic failure does not change frame acceptance.
    }
    if (!p->capture.Done()) {
        const bool allowed=p->backend->Allowed();
        if(first_poll) {
            try { Save("render-poll-allowed",std::string("AEHL-CAL-POLL-1\nallowed=")+(allowed?"YES":"NO")+"\n"); }
            catch (...) {}
        }
        if (!allowed && !p->canceled) { p->canceled=true;
            const bool okay=p->capture.Cancel();
            Save("render-cancel",std::string("AEHL-CAL-CANCEL-1\nack=")+(okay?"YES":"NO")+"\n"); }
        return true;
    }
    bool frame=false;
    std::string bytes;
    std::uint64_t after=0;
    const char* phase="before-copy";
    try {
        FrameBoundary(0); Require(p->backend->Allowed()); FrameBoundary(1);
        phase="copy"; FrameBoundary(2); bytes=p->capture.Copy(); FrameBoundary(3);
        phase="marker-after";
        FrameBoundary(4); after=p->backend->MarkerCounter(p->result.key); FrameBoundary(5);
        Require(after>p->before); phase="owned-snapshot";
        FrameBoundary(6); const bool owned=p->backend->OwnedSnapshot(true)==p->project; FrameBoundary(7);
        Require(owned); FrameBoundary(8); Require(p->backend->Allowed()); FrameBoundary(9);
        frame=true;
    } catch (...) { p->result.outcome=startup_calibration::Outcome::PartialUnknown; FrameDiagnostic(*p,phase); }
    bool released=false;
    try { FrameBoundary(10); released=p->capture.Release(); FrameBoundary(11); } catch (...) { cleanup_ok=false; }
    if (!released) cleanup_ok=false;
    pending=nullptr; // completion consumed before any fallible journal write
    try {
    if (frame) {
        Save("frame.argb",bytes);
        Save("frame-metadata",std::string("AEHL-CAL-FRAME-1\nbuild=")+calibration_build+
            "\nwidth=64\nheight=48\norder=ARGB8\nstride=256\nsource_rowbytes="+
            std::to_string(p->capture.rowbytes)+"\nworld_type=8\ntime=1/24\nworking_space=NONE\n"+
            "counter_before="+std::to_string(p->before)+"\ncounter_after="+std::to_string(after)+"\n");
    }
    } catch (...) { frame=false; p->result.outcome=startup_calibration::Outcome::PartialUnknown; }
    auto result=p->result;
    if (frame) result.stage="public-async-frame-captured";
    FrameBoundary(12); const bool safe=released && p->backend->CleanupSafe(); FrameBoundary(13);
    if (released) { FrameBoundary(14); delete p; FrameBoundary(15); } // after checked cleanup
    FrameBoundary(16); Publish(result,frame,safe); FrameBoundary(17);
    return true;
}

#ifdef AEHL_GENERIC_RUNTIME
// Manual selection is bound to a single blank project, process and deadline.
// No guest loads while waiting for the external inventory and user consent.
struct PendingChoice {
    std::string request_prefix, observer;
    std::unique_ptr<Backend> backend;
};
std::unique_ptr<PendingChoice> choosing;

[[maybe_unused]] bool AwaitChoice() {
    if (generic_auto) return false;
#ifdef AEHL_PICK_RENDER
    if (choosing && choosing->backend->choice_.empty()) {
        DiagnosticStage("runtime-await-refresh");
        Require(choosing->backend->ObservationAllowed() && !Exists("request") && !Exists("generic-choice"));
        choosing->backend->CheckReload();
    } else
#endif
    if (choosing) {
        DiagnosticStage("runtime-pick-deadline");
        Require(choosing->backend->ObservationAllowed());
        return !Exists("request");
    }
    DiagnosticStage("runtime-pick-order");
    Require(!Exists("request"));
#ifdef AEHL_PICK_RENDER
    const bool reload = !choosing && Exists("pick-reload");
    if (!reload && !Exists("generic-pick")) return true;
    DiagnosticStage("runtime-pick-auth");
    const auto text = Read(reload ? "pick-reload" : "generic-pick");
#else
    if (!Exists("generic-pick")) return true;
    DiagnosticStage("runtime-pick-auth");
    const auto text = Read("generic-pick");
#endif
    std::istringstream input(text);
    std::string ignored, binary;
    std::uint64_t deadline = 0;
    Require(bool(input >> ignored >> ignored >> ignored >> ignored >> deadline >> ignored >> binary));
    const auto prefix = std::string("AEHL-CAL-REQUEST-2 ") + calibration_token + " " +
        std::to_string(getpid()) + " " + std::to_string(Birth()) + " " + std::to_string(deadline) + " ";
#ifdef AEHL_PICK_RENDER
    const auto command = prefix + (reload ? "OWNED-GENERIC-RELOAD " : "OWNED-GENERIC-PICK ") + binary;
    if (choosing) Require(binary == choosing->observer && prefix == choosing->request_prefix);
    if (reload) Require(text == command + "\n");
#else
    const auto command = prefix + "OWNED-GENERIC-PICK " + binary;
#endif
    std::string catalog_digest;
    if (text != command + "\n") {
        Require(bool(input >> catalog_digest) && catalog_digest.size() == 64);
    }
    Require(text == command + (catalog_digest.empty() ? "" : " " + catalog_digest) + "\n" &&
            deadline > Now() && deadline-Now() <= request_limit &&
            Module() == calibration_module && Executable() == calibration_executable);
    const auto self = resident_binding::Resolve({calibration_module, Digest(binary)}, {"_AEHL_CalibrationBuildIdentity"});
    Require(self.functions.at("_AEHL_CalibrationBuildIdentity") == reinterpret_cast<void*>(&AEHL_CalibrationBuildIdentity));
    if (!choosing) {
        choosing = std::make_unique<PendingChoice>();
        choosing->request_prefix = prefix;
        choosing->observer = binary;
        choosing->backend = std::make_unique<Backend>(deadline);
    }
#ifdef AEHL_PICK_RENDER
    if (reload) {
        choosing->backend->Reload(text);
        return true;
    }
#endif
    choosing->backend->Pick(text, catalog_digest);
    return true;
}
#endif
#ifdef AEHL_REQUIRE_ABSENCE
bool AwaitAbsence() {
    if (exclusion) {
        Require(Now() < exclusion->deadline && generic_effect::Absence::Clock::now() < exclusion->stop);
        return false;
    }
    DiagnosticStage("absence-order");
    Require(!slotset_index && !Exists("request") && !Exists("absence-proof") && !Exists("consumed"));
    if (!Exists("absence-request")) return true;
    DiagnosticStage("absence-request");
#ifdef AEHL_PICK_RENDER
    Require(choosing && !generic_auto && !Exists("generic-candidate"));
    auto probe = std::make_unique<generic_effect::Absence>(Read("absence-request", 2048),
        calibration_token, getpid(), Birth(), Now(), true);
    Require(probe->observer == choosing->observer && Module() == calibration_module &&
            Executable() == calibration_executable && probe->slot >= 0 && static_cast<unsigned>(probe->slot) < slot_count);
    slotset_index = static_cast<unsigned>(probe->slot);
    Require(generic_effect::SlotFits(ActiveSlot().flags, ActiveSlot().flags2, probe->flags, probe->flags2));
    choosing->backend->CheckChoice(*probe);
#else
    auto probe = std::make_unique<generic_effect::Absence>(Read("absence-request", 2048),
        calibration_token, getpid(), Birth(), Now());
    Require(generic_auto && Module() == calibration_module && Executable() == calibration_executable);
#endif
    const auto self = resident_binding::Resolve({calibration_module, Digest(probe->observer)},
                                                {"_AEHL_CalibrationBuildIdentity"});
    Require(self.functions.at("_AEHL_CalibrationBuildIdentity") == reinterpret_cast<void*>(&AEHL_CalibrationBuildIdentity));
    DiagnosticStage("absence-destination");
    ExclusionDirectory(true);
    {
#ifdef AEHL_PICK_RENDER
        auto& scan = *choosing->backend;
#else
        Backend scan(probe->deadline);
#endif
        probe->revision = scan.BlankProjectRevision();
        DiagnosticStage("absence-dyld");
        probe->Image();
        DiagnosticStage("absence-registry");
        probe->Registry(scan);
        DiagnosticStage("absence-dyld-after");
        probe->Image();
        Require(scan.BlankProjectRevision() == probe->revision && probe->revision > 0 && scan.ObservationAllowed());
    }
    DiagnosticStage("absence-publication");
    ExclusionDirectory(true);
    Require(!Exists("request") && cleanup_ok && Read("absence-request", 2048) == probe->request &&
            Now() < probe->deadline && generic_effect::Absence::Clock::now() < probe->stop);
    probe->proof = std::string("AEHL-ABSENCE-1\nbuild=") + calibration_build +
        "\npid=" + std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) +
        "\nregistry_sha256=" + probe->registry + "\ncount=" + std::to_string(probe->count) +
        "\ntraversed=" + std::to_string(probe->count) +
        "\nterminal=EXPLICIT_NONE\nguest_matches=0\nimage=ABSENT\nmatch_hex=" + Hex(probe->match) +
        "\nbasename_hex=" + Hex(probe->basename) + "\nuuid=" + probe->uuid +
        "\nsource_sha256=" + probe->source_sha256 + "\n";
#ifdef AEHL_PICK_RENDER
    probe->proof += "flags=" + std::to_string(probe->flags) + "\nflags2=" + std::to_string(probe->flags2) +
                    "\nslot=" + std::to_string(probe->slot) + "\n";
    choosing->backend->CheckChoice(*probe);
#endif
    Save("absence-proof", probe->proof);
    exclusion = std::move(probe);
    return true;
}
#endif
struct PendingNames {
    std::unique_ptr<Backend> backend;
#if defined(AEHL_SIMPLEST_HOT) || defined(AEHL_SIMPLEST_PROJECT) || defined(AEHL_RSMB_MOTION) || defined(AEHL_GENERIC_BRIDGE)
    std::string original_request;
#endif
    startup_calibration::Authorization request, bound;
    startup_names::Schedule schedule;
    std::uint64_t start;
    std::int64_t revision = 0;
    std::int32_t key = 0, count = 0;
    startup_names::Selection selection;
    explicit PendingNames(std::uint64_t time = MonotonicMillis()) : schedule(time), start(time) {}
};
std::unique_ptr<PendingNames> names;
#ifdef AEHL_SCENE_PAIR
std::unique_ptr<Backend> second_backend;
#endif
void FinishCalibration(std::unique_ptr<Backend> backend,
                       const startup_calibration::Authorization& request,
                       const startup_calibration::Authorization& bound) {
        const auto result=once.Run<request_limit>(request,bound,*backend);
#ifdef AEHL_GENERIC_BRIDGE
        if (result.outcome != startup_calibration::Outcome::ListedApplied || !cleanup_ok) {
            DiagnosticStage(result.stage);
            throw std::runtime_error("generic apply failed");
        }
#endif
#if !defined(AEHL_SAMPLE_REFERENCE) || defined(AEHL_PARAMETER_BRIDGE) || defined(AEHL_GENERIC_BRIDGE)
        ObserveMarkerStartup();
#endif
        if(queue_control) {
            bool done=false;
            if(result.outcome==startup_calibration::Outcome::ListedApplied && cleanup_ok) {
                try {done=backend->QueueControl(result.key,request.deadline);}
                catch (...) {
#ifdef AEHL_GENERIC_BRIDGE
                    throw; // Preserve the failing stage and the one-shot slot diagnostics.
#endif
#ifdef AEHL_SIMPLEST_BRIDGE
                    // Exclusive journal creation preserves a more specific earlier refusal.
                    Backend::SampleCheck{"QUEUE", diagnostic_stage}.Refusal(result.key);
#endif
                }
            }
#ifdef AEHL_SIMPLEST_BRIDGE
            else Backend::SampleCheck{"CALIBRATION", result.stage}.Refusal(result.key);
#endif
            const bool safe=done && backend->CleanupSafe(true);
            backend.reset(); // Release native suites before asserting cleanup PASS.
            Save("result",std::string("AEHL-CAL-RESULT-2\nbuild=")+calibration_build+
                "\nstatus="+(done && cleanup_ok ? "LISTED_APPLIED_QUEUE_EXPORTED" :
                    result.outcome==startup_calibration::Outcome::Refused ? "REFUSED" : "PARTIAL_UNKNOWN")+
                "\nstage=queue-control\nkey="+std::to_string(result.key)+
                "\ncleanup="+(cleanup_ok?"PASS":"FAIL")+"\ncleanup_safe="+(safe?"YES":"NO")+
                "\nrender="+(done?"QUEUE_PIXEL_CHECK_PENDING":"NOT_RUN_OR_UNKNOWN")+"\n");
            return;
        }
        if (result.outcome==startup_calibration::Outcome::ListedApplied && cleanup_ok) {
            pending=new PendingFrame(std::move(backend),result,request.deadline);
            try { pending->Start(); } catch (...) {
                FrameDiagnostic(*pending,"start");
                Save("render-submit-failed","AEHL-CAL-SUBMIT-UNKNOWN\n");
                if (pending->capture.Pending()) return;
                const bool safe=pending->backend->CleanupSafe();
                if (!pending->capture.Release()) cleanup_ok=false;
                delete pending; pending=nullptr;
                auto failed=result; failed.outcome=startup_calibration::Outcome::PartialUnknown;
                Publish(failed,false,safe);
            }
        } else {
            const bool safe=backend->CleanupSafe(); backend.reset(); Publish(result,false,safe);
        }
}
bool PollNames() {
    if (!names) return false;
    diagnostic_stage="name-observation-deadline";
    Require(names->request.deadline > Now());
#ifdef AEHL_GENERIC_PROJECT
    if (names->schedule.Done()) {
        if (!names->backend->PollPanel()) return true;
        auto ready = std::move(names);
        ObserveMarkerStartup();
        ready->backend.reset();
        Save("result",std::string("AEHL-CAL-RESULT-2\nbuild=")+calibration_build+
            "\nstatus="+(cleanup_ok ? "LISTED_APPLIED" : "PARTIAL_UNKNOWN")+
            "\nstage=generic-project\nkey="+std::to_string(ready->key)+
            "\ncleanup="+(cleanup_ok?"PASS":"FAIL")+"\ncleanup_safe=NO\nrender=NOT_RUN\n");
        return true;
    }
#elif defined(AEHL_SIMPLEST_PROJECT)
    if (names->schedule.Done()) {
        if (!names->backend->PollProject()) return true;
        auto ready = std::move(names);
        ObserveMarkerStartup();
        ready->backend.reset();
        Save("result",std::string("AEHL-CAL-RESULT-2\nbuild=")+calibration_build+
            "\nstatus="+(cleanup_ok ? "LISTED_APPLIED_QUEUE_EXPORTED" : "PARTIAL_UNKNOWN")+
            "\nstage=project\nkey="+std::to_string(ready->key)+
            "\ncleanup="+(cleanup_ok?"PASS":"FAIL")+"\ncleanup_safe="+(cleanup_ok?"YES":"NO")+
            "\nrender=QUEUE_PIXEL_CHECK_PENDING\n");
        return true;
    }
#elif defined(AEHL_SIMPLEST_HOT)
    if (names->schedule.Done()) {
        if (!names->backend->PollHot()) return true;
        auto ready = std::move(names);
        queue_control = true;
        FinishCalibration(std::move(ready->backend), ready->request, ready->bound);
        return true;
    }
#endif
    const auto now=MonotonicMillis();
    if (!names->schedule.Due(now)) return true;
    const auto index=names->schedule.Index();
#ifdef AEHL_CHECK_EMPTY_DESTINATION
    names->backend->CheckAbsent();
#endif
    const auto snapshot=startup_names::Observe(*names->backend,calibration_name,calibration_match
#ifdef AEHL_SNAPSHOT_MATCH
        ,[&]() {if(registry_observation) names->backend->BeginDiscovery();}
#endif
    );
    std::ostringstream text;
    text << "AEHL-CAL-NAMES-1\nbuild=" << calibration_build << "\nsample=" << index
        << "\nelapsed_ms=" << now-names->start << "\ncount=" << snapshot.count
        << "\ntraversed=" << snapshot.traversed << "\nexact=" << snapshot.exact
        << "\nrevision=" << snapshot.revision << "\ncomplete=" << (snapshot.complete?"YES":"NO")
        << "\nstage=" << snapshot.stage << "\nown_observations=" << snapshot.own.size() << '\n';
#ifdef AEHL_REFERENCE_QUEUE
    text << "terminal=" << snapshot.terminal << '\n';
#endif
    for (std::size_t i=0;i<snapshot.own.size();++i) {
        const auto& entry=snapshot.own[i];
        text << "own_" << i << "_key=" << entry.key
             << "\nown_" << i << "_name_hex=" << Hex(entry.name)
             << "\nown_" << i << "_match_hex=" << Hex(entry.match) << '\n';
    }
    const auto file="names-"+std::to_string(index); Save(file.c_str(),text.str());
    diagnostic_stage=snapshot.stage;
    Require(snapshot.complete);
#ifdef AEHL_REQUIRE_ABSENCE
#ifdef AEHL_SCENE_PAIR
    if (pair_scene == 1)
#endif
        Require(exclusion && snapshot.revision == exclusion->revision);
#endif
#ifdef AEHL_SCENE_PAIR
    if (!index && pair_scene == 2) Require(names->revision == snapshot.revision);
#endif
    if (index==0) names->revision=snapshot.revision;
    diagnostic_stage="name-observation-between-samples-project-changed";
    Require(names->revision==snapshot.revision);
#ifdef AEHL_REFERENCE_QUEUE
    const auto exact = startup_names::Select(snapshot, calibration_name, calibration_match);
    Require(exact.valid && exact.metadata && snapshot.own.size() == 1);
    if (index == 0) { names->key = exact.metadata; names->count = snapshot.count; }
    Require(names->key == exact.metadata && names->count == snapshot.count);
#endif
    if (registry_observation) {
        diagnostic_stage="registry-observation-own-marker";
        const auto selected = startup_names::Select(snapshot, calibration_name, calibration_match
#ifdef AEHL_REGISTRATION_ROUTE_RESOURCE_MATCH
            , AEHL_REGISTRATION_ROUTE_RESOURCE_MATCH
#endif
        );
        Require(selected.valid);
#ifdef AEHL_RESOURCE_ONLY_MARKER
        diagnostic_stage="resource-only-marker-witness";
        Require(startup_marker::ResourceOnlyWitness(ReadMarkerStartup()) && selected.metadata == 0 && selected.resource != 0);
#endif
        const auto key = selected.Key();
        if (index == 0) { names->key = key; names->count = snapshot.count; names->selection = selected; }
        Require(selected.metadata == names->selection.metadata && selected.resource == names->selection.resource);
        Require(key == names->key && snapshot.count == names->count);
#ifdef AEHL_SNAPSHOT_MATCH
        if(index==0) names->backend->CaptureSelected(key,snapshot);
#endif
    }
    names->schedule.Advance();
    if (names->schedule.Done()) {
#ifdef AEHL_GENERIC_PROJECT
        names->backend->BeginPanel(names->key, names->count, names->revision, names->original_request);
        return true;
#elif defined(AEHL_GENERIC_BRIDGE)
        names->backend->BeginGeneric(names->key, names->count, names->revision, names->original_request);
#endif
#ifdef AEHL_RSMB_MOTION
        auto motion = std::move(names);
        motion->backend->Motion(motion->key, motion->count, motion->revision, motion->original_request);
        ObserveMarkerStartup();
#ifdef AEHL_SCENE_PAIR
        const auto fresh = motion->backend->FreshProject();
        const auto next_revision = motion->backend->next_revision;
#endif
        motion->backend.reset();
        Save("result",std::string("AEHL-CAL-RESULT-2\nbuild=")+calibration_build+
            "\nstatus="+(cleanup_ok ? "LISTED_APPLIED_QUEUE_EXPORTED" : "PARTIAL_UNKNOWN")+
            "\nstage=rsmb-motion\nkey="+std::to_string(motion->key)+
            "\ncleanup="+(cleanup_ok?"PASS":"FAIL")+"\ncleanup_safe="+(cleanup_ok?"YES":"NO")+
            "\nrender=QUEUE_PIXEL_CHECK_PENDING\n");
#ifdef AEHL_SCENE_PAIR
        Require(cleanup_ok && Read("request") == motion->original_request);
        if (pair_scene == 1) {
            DiagnosticStage("pair-advance");
            Require(second_backend && next_revision > 0 && fresh);
            pair_scene = 2;
#ifdef AEHL_GENERIC_SLOTSET
            slotset_index = 2;
#endif
            second_backend->ExpectFresh(fresh);
            Require(second_backend->BlankProjectRevision() == next_revision);
            names = std::make_unique<PendingNames>();
            names->backend = std::move(second_backend);
            names->request = motion->request;
            names->bound = motion->bound;
            names->original_request = motion->original_request;
            names->revision = next_revision;
        } else {
            Require(pair_scene == 2 && !second_backend);
            const auto complete = Read("result");
            pair_scene = 0;
            Save("result", complete);
        }
#endif
        return true;
#elif defined(AEHL_SIMPLEST_PROJECT)
        names->backend->ExpectBridge(names->key, names->count);
        names->backend->BeginProject(names->original_request, names->revision);
        return true;
#elif defined(AEHL_SIMPLEST_HOT)
        names->backend->ExpectBridge(names->key, names->count);
        names->backend->ObserveBridge(names->key, false);
        ObserveMarkerStartup("marker-absent");
        names->backend->BeginHot(names->original_request, names->revision);
        return true;
#endif
        auto ready=std::move(names); // consumed before any fallible host operation
        if (registry_observation) {
#ifdef AEHL_SIMPLEST_ABSENCE
            ready->backend->ExpectBridge(ready->key, ready->count);
            ready->backend->ObserveBridge(ready->key, false);
#endif
            ObserveMarkerStartup();
            const bool safe = ready->backend->ObservationSafe(ready->revision);
            ready->backend.reset(); // Suite releases precede resource-cleanup assertion.
            Save("result",std::string("AEHL-CAL-RESULT-2\nbuild=")+calibration_build+
                "\nstatus="+(safe && cleanup_ok ? "LISTED_OBSERVED" : "PARTIAL_UNKNOWN")+
                "\nstage=registry-observation\nkey="+std::to_string(ready->key)+
                "\ncleanup="+(cleanup_ok?"PASS":"FAIL")+"\ncleanup_safe="+(safe?"YES":"NO")+
                "\nrender=NOT_RUN\napply=NOT_RUN\n");
            return true;
        }
#if defined(AEHL_MARKER_BRIDGE) || defined(AEHL_PARAMETER_BRIDGE)
        DiagnosticStage("guest-image-before-connect");
        CheckGuestImage(false);
#endif
#if defined(AEHL_MARKER_BRIDGE) || (defined(AEHL_SAMPLE_REFERENCE) && !defined(AEHL_GENERIC_RUNTIME))
        ready->backend->ExpectBridge(ready->key, ready->count);
#endif
        FinishCalibration(std::move(ready->backend),ready->request,ready->bound);
    }
    return true;
}

#ifdef AEHL_GUARDED_IDLE
__attribute__((noinline,disable_tail_calls))
A_Err IdleBody(AEGP_GlobalRefcon, AEGP_IdleRefcon, A_long*) noexcept {
#else
A_Err Idle(AEGP_GlobalRefcon, AEGP_IdleRefcon, A_long*) noexcept {
#endif
    if (pthread_main_np() != 1) return 0;
    if (idle_active) { if (match_call_active) match_call_reentry = true; return 0; }
    idle_active=true;
    struct IdleReset { ~IdleReset() { idle_active=false; } } reset;
    try {
        if (PollFrame() || PollNames() || consumed) return 0;
#ifdef AEHL_PICK_RENDER
        if (!choosing || choosing->backend->choice_.empty()) {
            DiagnosticStage("pick-before-probe");
            Require(!Exists("absence-request") && !Exists("absence-proof") && !Exists("generic-candidate"));
            ExclusionDirectory(true);
            if (AwaitChoice()) return 0;
        }
        Require(choosing && choosing->backend->ObservationAllowed());
#endif
#ifdef AEHL_REQUIRE_ABSENCE
        if (AwaitAbsence()) return 0;
#endif
#if defined(AEHL_GENERIC_RUNTIME) && !defined(AEHL_GENERIC_PROJECT)
        if (AwaitChoice()) return 0;
#endif
        DiagnosticStage("request-discovery");
        if (!Exists("request")) return 0;
        consumed = true; // before parsing, acquisition, reentry or any host operation
        RequestTiming(0);
        startup_calibration::Authorization request;
        std::string schema, ownership, binary, trailing;
        DiagnosticStage("request-read");
        std::istringstream input(Read("request"));
        DiagnosticStage("request-parse-fields");
        Require(static_cast<bool>(input >> schema >> request.token >> request.pid >> request.birth >> request.deadline >> ownership >> binary));
        RequestTiming(1, request.deadline);
        DiagnosticStage("request-parse-contract");
#ifdef AEHL_GENERIC_BRIDGE
#ifdef AEHL_GENERIC_PROJECT
        constexpr auto mode = "OWNED-GENERIC-PROJECT";
#elif defined(AEHL_GENERIC_SLOTSET)
#ifdef AEHL_SCENE_PAIR
        Require(generic_auto && !slotset_index && ownership == "OWNED-GENERIC-PAIR");
        constexpr auto mode = "OWNED-GENERIC-PAIR";
        std::string second_digest;
        slotset_index = 1;
#elif defined(AEHL_PICK_RENDER)
        Require(!generic_auto && choosing && exclusion && exclusion->slot == static_cast<int>(slotset_index) &&
                ownership == "OWNED-GENERIC-PICK-RENDER");
        constexpr auto mode = "OWNED-GENERIC-PICK-RENDER";
#elif defined(AEHL_REQUIRE_ABSENCE)
        Require(generic_auto && !choosing && !slotset_index && ownership == "OWNED-GENERIC-GLOW");
        constexpr auto mode = "OWNED-GENERIC-GLOW";
        slotset_index = 2;
#else
        Require(!slotset_index && (ownership == "OWNED-GENERIC-RETIME" || ownership == "OWNED-GENERIC-GLOW"));
        const auto mode = ownership;
        slotset_index = ownership == "OWNED-GENERIC-GLOW" ? 2 : 1;
#endif
        std::set<std::string> modules, hashes, labels, matches;
        for (unsigned n = 0; n < slot_count; ++n) {
            const auto& slot = generic_slots::slots[n];
            Require(generic_effect::SlotIndex(slot.flags, slot.flags2) == static_cast<int>(n) &&
                    generic_effect::SlotFits(slot.flags, slot.flags2, slot.flags, slot.flags2) &&
                    !std::strcmp(slot.build, calibration_build) && modules.insert(slot.module).second &&
                    hashes.insert(slot.sha256).second && labels.insert(slot.name).second &&
                    matches.insert(slot.match).second);
        }
#elif defined(AEHL_GENERIC_UNIVERSAL)
        constexpr auto mode = "OWNED-GENERIC-UNIVERSAL";
#elif defined(AEHL_RSMB_MOTION)
        constexpr auto mode = "OWNED-GENERIC-MOTION";
#else
        constexpr auto mode = "OWNED-GENERIC-OPACITY";
        queue_control = true;
#endif
#ifdef AEHL_GENERIC_RUNTIME
        std::string descriptor_digest;
        const auto prefix = std::string("AEHL-CAL-REQUEST-2 ") + calibration_token + " " +
            std::to_string(getpid()) + " " + std::to_string(Birth()) + " " + std::to_string(request.deadline) + " ";
#ifdef AEHL_SCENE_PAIR
        Require(bool(input >> descriptor_digest >> second_digest) && descriptor_digest.size() == 64 &&
                second_digest.size() == 64 && descriptor_digest != second_digest &&
                input.str() == prefix + mode + " " + binary + " " + descriptor_digest + " " + second_digest + "\n" &&
                !choosing);
#else
        Require(bool(input >> descriptor_digest) && descriptor_digest.size() == 64 &&
                input.str() == prefix + mode + " " + binary + " " + descriptor_digest + "\n" &&
#ifdef AEHL_GENERIC_PROJECT
                !choosing && !generic_auto);
#else
                (generic_auto || (choosing && prefix == choosing->request_prefix && binary == choosing->observer)));
#endif
#endif
#else
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == mode);
#endif
#elif defined(AEHL_SCENE_PAIR)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-NATIVE-PAIR" &&
                input.str() == std::string("AEHL-CAL-REQUEST-2 ") + calibration_token + " " +
                    std::to_string(getpid()) + " " + std::to_string(Birth()) + " " +
                    std::to_string(request.deadline) + " OWNED-NATIVE-PAIR " + binary + "\n" &&
                generic_effect::SlotIndex(calibration_guest_flags, calibration_guest_flags2) == 1 &&
                generic_effect::SlotIndex(calibration_second_flags, calibration_second_flags2) == 2);
#elif defined(AEHL_SCENE_RETIME)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-NATIVE-RETIME" &&
                generic_effect::SlotIndex(calibration_guest_flags, calibration_guest_flags2) == 1);
#elif defined(AEHL_SCENE_GLOW)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-NATIVE-GLOW" &&
                generic_effect::SlotIndex(calibration_guest_flags, calibration_guest_flags2) == 2);
#elif defined(AEHL_NATIVE_MOTION)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-NATIVE-MOTION");
#elif defined(AEHL_RSMB_MOTION)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-RSMB-MOTION");
#elif defined(AEHL_PIPL_BRIDGE)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-PIPL-BRIDGE");
        queue_control = true;
#elif defined(AEHL_SIMPLEST_PROJECT)
        // Selection validates the complete request including the pinned file suffix.
        Require(schema == "AEHL-CAL-REQUEST-2" &&
                (ownership == "OWNED-SIMPLEST-PROJECT" || ownership == "OWNED-SIMPLEST-RESTART"));
#elif defined(AEHL_SIMPLEST_ABSENCE)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-SIMPLEST-ABSENCE");
#elif defined(AEHL_SIMPLEST_HOT)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-SIMPLEST-HOT");
#elif defined(AEHL_SAMPLE_REFERENCE)
#ifdef AEHL_SIMPLEST_BRIDGE
        constexpr auto mode = "OWNED-SIMPLEST-BRIDGE";
#elif defined(AEHL_SIMPLEST)
        constexpr auto mode = "OWNED-SIMPLEST-NATIVE";
#elif defined(AEHL_SKELETON_BRIDGE)
        constexpr auto mode = "OWNED-GAIN-BRIDGE";
#else
        constexpr auto mode = "OWNED-GAIN-NATIVE";
#endif
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == mode);
        queue_control = true;
#elif defined(AEHL_MARKER_BRIDGE)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-BRIDGE-QUEUE");
        queue_control = true;
#elif defined(AEHL_REFERENCE_QUEUE)
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" && ownership == "OWNED-REFERENCE-QUEUE");
        queue_control = true;
#else
        Require(!(input >> trailing) && schema == "AEHL-CAL-REQUEST-2" &&
            (ownership == "OWNED-STARTUP-APPLY-RENDER" || ownership == "OWNED-STARTUP-QUEUE-CONTROL" ||
             ownership == "OWNED-STARTUP-REGISTRY-OBSERVATION"));
#ifdef AEHL_GUARDED_IDLE
        Require(ownership=="OWNED-STARTUP-REGISTRY-OBSERVATION");
#endif
        queue_control=ownership == "OWNED-STARTUP-QUEUE-CONTROL";
        registry_observation=ownership == "OWNED-STARTUP-REGISTRY-OBSERVATION";
#endif
#ifdef AEHL_REGISTRATION_ROUTE_RESOURCE_MATCH
        Require(registry_observation); // Contrast artifact cannot enter Apply/render even via a direct request.
#endif
        request.owned_blank_project = true;
        DiagnosticStage("request-process-birth");
        const startup_calibration::Authorization bound{calibration_token, getpid(), Birth(), 0, true};
        DiagnosticStage("request-token"); Require(request.token == bound.token);
        DiagnosticStage("request-process"); Require(request.pid == bound.pid && request.birth == bound.birth);
        DiagnosticStage("request-deadline"); RequestTiming(2, request.deadline);
        Require(request.deadline > Now() && request.deadline - Now() <= request_limit);
        DiagnosticStage("request-module-path"); Require(Module() == calibration_module);
        DiagnosticStage("request-executable-path"); Require(Executable() == calibration_executable);
        DiagnosticStage("request-resident-binding");
        RequestTiming(3, request.deadline);
        const auto self = [&] {
            resident_binding::Difference difference;
            try { return resident_binding::Resolve({calibration_module, Digest(binary)}, {"_AEHL_CalibrationBuildIdentity"}, &difference); }
            catch (const resident_binding::Failure& error) {
                DiagnosticStage(error.stage());
                if (std::strcmp(error.stage(), "resident-text-mismatch") == 0) diagnostic_difference = difference;
                throw;
            }
        }();
        RequestTiming(4, request.deadline);
        DiagnosticStage("request-resident-symbol");
        Require(self.functions.at("_AEHL_CalibrationBuildIdentity") == reinterpret_cast<void*>(&AEHL_CalibrationBuildIdentity));
#ifdef AEHL_REQUIRE_ABSENCE
        DiagnosticStage("absence-bound-request");
        CheckExclusion();
        Require(request.deadline == exclusion->deadline && binary == exclusion->observer);
        exclusion->Image();
#endif
#ifdef AEHL_SCENE_PAIR
        DiagnosticStage("pair-preflight");
        Require(!pair_scene && !second_backend && !Exists("consumed") && !Exists("pair-transition"));
        pair_scene = 2;
        second_backend = std::make_unique<Backend>(request.deadline);
#ifdef AEHL_GENERIC_SLOTSET
        slotset_index = 2;
        second_backend->Select(second_digest);
        slotset_index = 1;
#endif
        pair_scene = 1;
#endif
        DiagnosticStage("request-names-allocation");
        names=std::make_unique<PendingNames>();
        names->request=request; names->bound=bound;
#if defined(AEHL_SIMPLEST_HOT) || defined(AEHL_SIMPLEST_PROJECT) || defined(AEHL_RSMB_MOTION) || defined(AEHL_GENERIC_BRIDGE)
        names->original_request = input.str();
#endif
#ifdef AEHL_CHECK_EMPTY_DESTINATION
        DiagnosticStage("simplest-destination-open");
#else
        DiagnosticStage("backend-prepare");
#endif
#ifdef AEHL_GENERIC_RUNTIME
        names->backend = choosing ? std::move(choosing->backend) : std::make_unique<Backend>(request.deadline);
        choosing.reset();
#ifndef AEHL_GENERIC_PROJECT
        names->backend->Select(descriptor_digest);
#endif
#else
        names->backend=std::make_unique<Backend>(request.deadline);
#endif
        PollNames();
#ifdef AEHL_TERMINAL_READER
    } catch (const startup_terminal::Refusal&) {
#ifdef AEHL_GUARDED_IDLE
        if(idle_protocol) idle_protocol->Fail();
#endif
        consumed=true;
        names.reset(); // Guarded owner cleanup; never retry Match or scan on RELEASE refusal.
        try { Save("result",std::string("AEHL-CAL-RESULT-2\nbuild=")+calibration_build+
            "\nstatus=REFUSED\nstage=terminal-gate-refusal\ncleanup="+(cleanup_ok?"PASS":"FAIL")+"\n"); }
        catch(...) {}
#endif
    } catch (...) {
#ifdef AEHL_GUARDED_IDLE
        if(idle_protocol) idle_protocol->Fail();
#endif
#if defined(AEHL_SIMPLEST_PROJECT) || defined(AEHL_RSMB_MOTION) || defined(AEHL_GENERIC_BRIDGE)
        try { throw; }
        catch (const resident_binding::Failure& error) { DiagnosticStage(error.stage()); }
        catch (...) {}
#endif
        consumed = true;
#ifdef AEHL_GENERIC_RUNTIME
        choosing.reset();
#endif
#ifdef AEHL_GENERIC_PROJECT
        const bool uncertain = names && names->backend && names->backend->PanelUnknown();
        if (names && names->backend) names->backend->StopPanel();
#endif
        names.reset();
#ifdef AEHL_SCENE_PAIR
        second_backend.reset();
#endif
        ObserveMarkerStartup();
        try {
          const auto details = DiagnosticDetails();
          bool started = Exists("begin");
#ifdef AEHL_GENERIC_PROJECT
          started = started || uncertain;
#endif
#ifdef AEHL_GENERIC_BRIDGE
          started = started || Exists("generic-started");
          try {
              const auto state = Backend::GenericState();
              Save("generic-failure", std::string("AEHL-GENERIC-FAILURE-1\nbuild=") + calibration_build +
                   "\nphase=" + std::to_string(state.phase) + "\nerror=" + std::to_string(state.error) +
                   "\ncommand=" + std::to_string(state.command) + "\nfailures=" + std::to_string(state.failures) +
                   "\nglobal=" + std::to_string(state.global) + "\nparameters=" + std::to_string(state.parameters) +
                   "\nsequences=" + std::to_string(state.sequences) + "\nrenders=" + std::to_string(state.renders) +
                   "\npre_renders=" + std::to_string(state.pre_renders) +
                   "\nsmart_renders=" + std::to_string(state.smart_renders) + "\n"
#ifdef AEHL_GENERIC_UNIVERSAL
                   + Backend::DispatchFields(state, true)
#endif
                   );
          } catch (...) {}
#endif
#ifdef AEHL_SCENE_PAIR
          started = started || Exists("consumed");
          pair_scene = 0;
#endif
          Save("result", std::string("AEHL-CAL-RESULT-2\nbuild=") + calibration_build +
            "\nstatus=" + (started ? "PARTIAL_UNKNOWN" : "REFUSED") +
            "\nstage=" + diagnostic_stage + "\ncleanup=" + (cleanup_ok ? "PASS" : "FAIL") + "\nrender=UNKNOWN\n" + details);
        } catch (...) {}
    }
    return 0;
}
#ifdef AEHL_GUARDED_IDLE
struct IdleLeave { idle_completion::Protocol* protocol=nullptr;std::uint64_t token=0; };
__attribute__((noinline,disable_tail_calls))
A_Err GuardedIdleDispatch(AEGP_GlobalRefcon global,AEGP_IdleRefcon refcon,A_long* sleep,IdleLeave& leave) noexcept {
    try {
        if(pthread_main_np()!=1) return 0; // Never touch producer state from a worker.
        std::uint64_t thread=0;Require(pthread_threadid_np(nullptr,&thread)==0 && thread);
        if(!idle_protocol) idle_protocol=std::make_unique<idle_completion::Protocol>(MonotonicMillis()+1,thread);
        idle_completion::Receipt receipt;
        const auto entry=idle_protocol->Enter(thread,receipt);
        if(entry==idle_completion::Entry::Refused) { if(match_call_active) match_call_reentry=true;return 0; }
        leave={idle_protocol.get(),idle_protocol->active()}; // Only this owner can leave.
        if(entry==idle_completion::Entry::Witness) {
            Require(startup_terminal::Clock::now()<idle_completion_deadline);
            Save("idle-completed",std::string("AEHL-IDLE-COMPLETED-1\nbuild=")+calibration_build+
                "\npid="+std::to_string(getpid())+"\nbirth="+std::to_string(Birth())+
                "\nepisode="+std::to_string(receipt.episode)+"\nprevious_idle="+std::to_string(receipt.previous)+
                "\ncurrent_idle="+std::to_string(receipt.current)+"\nthread="+std::to_string(receipt.thread)+
                "\ncall="+std::to_string(receipt.call)+"\nstatus="+std::to_string(receipt.status)+
                "\ncleanup=PASS\nreentry=NO\n");
            Require(!idle_protocol->failed());
            return 0; // No PollFrame/PollNames/discovery/Match on witness entry.
        }
        if(idle_protocol->selected()) return 0; // Consumed episode: never resume polling.
        const auto result=IdleBody(global,refcon,sleep);
        if(idle_protocol->selected()==leave.token) {
            names.reset(); // Suites/snapshot/provider cleanup while whole callback guarded.
            Require(cleanup_ok && !idle_protocol->failed() && startup_terminal::Clock::now()<idle_scope_deadline && startup_terminal::Clock::now()<idle_return_deadline);
            Save("idle-return-ready",std::string("AEHL-IDLE-RETURN-READY-1\nbuild=")+calibration_build+
                "\nidle="+std::to_string(leave.token)+"\ncleanup=PASS\n");
            Require(startup_terminal::Clock::now()<idle_scope_deadline && startup_terminal::Clock::now()<idle_return_deadline);
            Require(idle_protocol->ReadyForReturn(leave.token,cleanup_ok));
            idle_completion_deadline=startup_terminal::Clock::now()+std::chrono::seconds(10); // New natural-Idle phase, set once.
        }
        return result;
    } catch(...) {
        if(idle_protocol) idle_protocol->Fail();
        if(leave.token) names.reset(); // Only the owner releases resources; nested refusal owns no token.
        return 0;
    }
}
__attribute__((noinline,disable_tail_calls))
A_Err Idle(AEGP_GlobalRefcon global,AEGP_IdleRefcon refcon,A_long* sleep) noexcept {
    IdleLeave leave;A_Err result=0;
    { result=GuardedIdleDispatch(global,refcon,sleep,leave); }
    if(leave.protocol) leave.protocol->FinalLeave(leave.token);
    return result; // Only scalar state and ordinary epilogue after FinalLeave.
}
#endif
} // namespace

extern "C" __attribute__((visibility("default")))
A_Err EntryPointFunc(SPBasicSuite* suites, A_long, A_long, AEGP_PluginID id, AEGP_GlobalRefcon*) noexcept {
    try {
        const char* token = std::getenv("AEHL_STARTUP_CALIBRATION_TOKEN");
        if (!suites || !token || std::string(token) != calibration_token || pthread_main_np() != 1 || consumed ||
            Executable() != calibration_executable || Module() != calibration_module)
            return 0;
        if (Exists("ready") || Exists("consumed") || Exists("result") || Exists("begin")) return 0;
#ifdef AEHL_PICK_RENDER
        Require(!Exists("pick-reload") && !Exists("pick-refreshed") && !Exists("generic-pick"));
#endif
        StartupStage(0);
        DiagnosticStage("idle-registration"); basic = suites; plugin_id = id;
        StartupStage(1);
        { Suite<AEGP_RegisterSuite5> registration(kAEGPRegisterSuite, kAEGPRegisterSuiteVersion5);
          StartupStage(2); StartupStage(3);
          DiagnosticStage("idle-registration");
          Require(registration.value->AEGP_RegisterIdleHook);
          const auto error = registration.value->AEGP_RegisterIdleHook(plugin_id, Idle, nullptr);
          diagnostic_host_error = error; diagnostic_host_error_known = true;
          Require(error == 0);
          StartupStage(4); }
        StartupStage(5);
        Require(cleanup_ok);
        StartupStage(6);
        Save("ready", std::string("AEHL-CAL-READY-1\nbuild=") + calibration_build + "\npid=" +
             std::to_string(getpid()) + "\nbirth=" + std::to_string(Birth()) + "\n");
        StartupStage(7);
    } catch (...) { consumed = true; }
    return 0;
}
