    // Isolated project profile. The panel never chooses the project or key.
    using PanelTarget = generic_project::Target;
    using PanelRow = generic_project::Row;
    std::unique_ptr<SavedProject> panel_file_;
    std::unique_ptr<generic_project::Host> panel_;
    std::string panel_session_, panel_path_, panel_sha_, panel_packet_, panel_event_, panel_ack_;
    std::string panel_choice_, panel_list_, panel_selected_ack_, panel_reload_ack_;
    std::uint32_t reload_seq_ = 0, connect_seq_ = 0, apply_seq_ = 0;
    std::uint64_t panel_next_ = 0;
    std::int64_t panel_revision_ = 0, panel_after_ = 0;
    bool panel_open_ = false, panel_attempted_ = false;
    PanelTarget panel_target_;

    static std::string PanelHash(const std::string& bytes) {
        const auto digest = resident_binding::Hash({bytes.begin(), bytes.end()});
        return Hex(std::string(digest.begin(), digest.end()));
    }
    static std::string Leaf(const char* prefix, std::uint32_t seq) {
        Require(seq >= 1 && seq <= 32);
        return std::string(prefix) + std::to_string(seq);
    }
    void VerifyProjectPath() {
        const auto* m = memory_.value;
        struct Handle {
            const AEGP_MemorySuite1* m;
            AEGP_MemHandle h = nullptr;
            ~Handle() { if (h && m->AEGP_FreeMemHandle(h)) cleanup_ok = false; }
        } path{m};
        AEGP_MemSize size = 0;
        auto get = project_suite_.value->AEGP_GetProjectPath;
        Require(get && !get(project_, &path.h) && path.h && !m->AEGP_GetMemHandleSize(path.h, &size) &&
                size >= (panel_path_.size()+1)*sizeof(A_UTF16Char));
        void* data = nullptr;
        Require(!m->AEGP_LockMemHandle(path.h, &data) && data);
        const auto* chars = static_cast<const A_UTF16Char*>(data);
        const bool same = std::equal(panel_path_.begin(), panel_path_.end(), chars) && !chars[panel_path_.size()];
        Require(!m->AEGP_UnlockMemHandle(path.h) && same);
    }
    std::int64_t PanelScene(PanelTarget target = {}, bool applied = false) {
        using startup_queue::Quote;
        auto script = std::string(R"JS((function(){
            var p=app.project,c=null,n=)JS") + Quote(calibration_fixture) + ",path=" + Quote(panel_path_) +
            ",m=" + Quote(calibration_match) + ",want=" + std::to_string(target.layer) +
            ",applied=" + (applied ? "true" : "false") + R"JS(;
            if(!p || !p.file || p.file.alias || p.file.fsName!==path || p.renderQueue.rendering ||
               p.renderQueue.numItems!==0 || (!applied && p.dirty) || p.bitsPerChannel!==8 ||
               p.linearBlending || p.linearizeWorkingSpace || (p.workingSpace!=='' && p.workingSpace!=='None'))
               return 'PROJECT';
            var solids=0,folders=0;
            for(var i=1;i<=p.numItems;i++) {
                var item=p.item(i);
                if(item instanceof CompItem && !c && item.name===n) c=item;
                else if(item instanceof FootageItem) solids++;
                else if(item instanceof FolderItem && item.numItems===2) folders++;
                else return 'ITEMS';
            }
            if(!c || c.id!==1 || c.width!==64 || c.height!==48 || c.numLayers!==2 ||
               c.duration!==1 || c.frameRate!==24 || c.useProxy || solids!==2 || folders>1) return 'SCENE';
            for(i=1;i<=2;i++) {
                var l=c.layer(i),fx=l.property('ADBE Effect Parade'),f=l.source,
                    pos=l.property('ADBE Transform Group').property('ADBE Position');
                if(!(l instanceof AVLayer) || l.locked || !l.enabled || !l.hasVideo || l.nullLayer ||
                   l.adjustmentLayer || l.solo || l.threeDLayer || !(f instanceof FootageItem) || f.useProxy ||
                   l.id!==(i===1?17:15) || f.name!==l.name || l.name!==(i===1?n:n+' Red') ||
                   pos.numKeys || pos.expressionEnabled || pos.value[0]!==(i===1?48:32) || pos.value[1]!==24)
                    return 'LAYER';
                if(applied && want===l.id) {
                    if(fx.numProperties!==1 || !l.effectsActive || !fx.property(1).enabled ||
                       fx.property(1).matchName!==m || fx.property(1).numProperties<1) return 'RESULT';
                } else if(fx.numProperties!==0) return 'DUPLICATE';
            }
            if(want && !applied && (p.activeItem!==c || c.selectedLayers.length!==1 ||
                c.selectedLayers[0].id!==want)) return 'SELECTION';
            return String(p.revision);
        })())JS";
        const auto response = Script(script);
        DiagnosticStage("panel-scene");
        const auto revision = std::stoll(response);
        Require(revision > 0 && response == std::to_string(revision));
        return revision;
    }
    void BeginPanel(std::int32_t key, std::int32_t count, std::int64_t revision, const std::string& request) {
        generic_request_ = request;
        generic_count_ = count;
        generic_key_ = key;
        DiagnosticStage("panel-input");
        panel_path_ = std::string(calibration_control) + "/Project.aep";
        startup_queue::Quote(panel_path_);
        panel_sha_ = request.substr(request.size()-65,64);
        panel_file_ = std::make_unique<SavedProject>();
        Require(!panel_ && !generic_auto && !Exists("generic-candidate") && Read("request") == request &&
                panel_file_->Hash() == panel_sha_ && panel_sha_ ==
                "064159cd0df13d32657d3682f5b4cd15cb0d8f3edeea6ab9be3df8748f2b483d");
        std::vector<A_UTF16Char> path(panel_path_.begin(), panel_path_.end());
        path.push_back(0);
        Require(Consume() && BlankProjectRevision() == revision && ObservationAllowed() &&
                project_suite_.value->AEGP_OpenProjectFromPath && cleanup_ok);
        AEGP_ProjectH opened = nullptr;
        DiagnosticStage("panel-open");
        Require(!project_suite_.value->AEGP_OpenProjectFromPath(path.data(), &opened) && opened);
        project_ = opened;
        GuardProject();
        VerifyProjectPath();
        panel_revision_ = PanelScene();
        std::string nonce(16, '\0');
        arc4random_buf(nonce.data(), nonce.size());
        panel_session_ = Hex(nonce);
        panel_ = std::make_unique<generic_project::Host>(panel_session_, panel_revision_);
        panel_->Open(*this);
    }
    bool Guard() {
        DiagnosticStage("panel-guard");
        Require(ObservationAllowed() && cleanup_ok && panel_file_->Hash() == panel_sha_ &&
                Read("request") == generic_request_ && NonOCIO());
        GuardProject();
        VerifyProjectPath();
        if (panel_open_) Require(Script("typeof $.global.AEHLGenericProject") == "function");
        return PanelScene() == panel_revision_ && cleanup_ok && ObservationAllowed();
    }
    std::string OpenPanel(const std::string& session, std::int64_t revision) {
        using startup_queue::Quote;
        Require(session == panel_session_ && revision == panel_revision_);
        const auto result = Script(std::string("(\n") + generic_project_panel + "\n)(" + Quote(session) + "," +
            std::to_string(deadline_) + "," + Quote(panel_path_) + "," + std::to_string(revision) + ")");
        panel_open_ = result == "OPEN";
        return result;
    }
    std::string Dispatch(const std::string& session, const std::string& op, std::uint32_t seq,
                         const std::string& payload) {
        using startup_queue::Quote;
        Require(session == panel_session_ && panel_open_ && ObservationAllowed());
        const auto result = Script("$.global.AEHLGenericProject(" + Quote(session) + "," + Quote(op) + "," +
            std::to_string(seq) + (payload.empty() ? "" : "," + payload) + ")");
        if (op == "POLL" && result != "WAIT") panel_packet_ = result;
        DiagnosticStage("panel-reply");
        return result;
    }
    void PanelEvent(std::uint32_t seq) {
        DiagnosticStage("panel-event");
        Require(!Exists(Leaf("panel-ack-",seq).c_str()));
        panel_event_ = panel_packet_ + "\n";
        Save(Leaf("panel-event-",seq).c_str(), panel_event_);
    }
    bool PanelAck(std::uint32_t seq, const std::string& digest) {
        DiagnosticStage("panel-ack");
        const auto ack = Leaf("panel-ack-",seq);
        if (!Exists(ack.c_str())) return false;
        auto expected = generic_request_.substr(0,generic_request_.size()-1);
        constexpr char mode[] = "OWNED-GENERIC-PROJECT";
        expected.replace(expected.find(mode),sizeof(mode)-1,"OWNED-GENERIC-ACK");
        expected += " " + PanelHash(panel_event_) + " " + digest + "\n";
        Require(Read(Leaf("panel-event-",seq).c_str()) == panel_event_ && Read(ack.c_str()) == expected);
        panel_ack_ = expected;
        return true;
    }
    void Reload(std::uint32_t seq) {
        Require(!connect_seq_ && !Exists(Leaf("panel-catalog-",seq).c_str()));
        reload_seq_ = seq;
        PanelEvent(seq);
    }
    bool CatalogReady(std::uint32_t seq, generic_project::Catalog& rows) {
        if (!Exists(Leaf("panel-ack-",seq).c_str())) return false;
        panel_list_ = Read(Leaf("panel-catalog-",seq).c_str(), 96*1024);
        Require(PanelAck(seq, PanelHash(panel_list_)) && panel_list_.back() == '\n');
        panel_reload_ack_ = panel_ack_;
        if (panel_list_ == "\n") return true;
        std::size_t at = 0;
        const auto field = [&](char delim) {
            const auto end = panel_list_.find_first_of("|\n",at);
            Require(end != panel_list_.npos && end > at && panel_list_[end] == delim);
            const auto value = panel_list_.substr(at,end-at);
            at = end+1;
            if (delim == '\n') return value;
            Require(value.size() <= 2048 && !(value.size()%2));
            std::string text;
            for (std::size_t i=0;i<value.size();i+=2) {
                unsigned c = 0;
                const auto pair = value.data()+i;
                const auto parsed = std::from_chars(pair,pair+2,c,16);
                Require(parsed.ec == std::errc{} && parsed.ptr == pair+2 && c >= 32 && c <= 126);
                text.push_back(static_cast<char>(c));
            }
            Require(Hex(text) == value);
            return text;
        };
        while (at < panel_list_.size()) {
            Require(rows.size()<32);
            PanelRow row{field('|'),field('|'),field('|'),field('|'),field('\n')};
            const auto parent = std::filesystem::path(row.source).parent_path();
            Require(parent != "/" && (rows.empty() || (rows.back().source < row.source &&
                    parent == std::filesystem::path(rows.back().source).parent_path())));
            Require(resident_binding::Path(row.source) && std::filesystem::canonical(row.source) == row.source &&
                    std::filesystem::is_directory(row.source));
            rows.push_back(std::move(row));
        }
        return true;
    }
    void CheckPanelCatalog() {
        Require(Read(Leaf("panel-ack-",reload_seq_).c_str()) == panel_reload_ack_ &&
                Read(Leaf("panel-catalog-",reload_seq_).c_str(),96*1024) == panel_list_);
    }
    void Select(std::uint32_t seq, std::uint32_t generation, std::uint32_t index, const PanelRow& row) {
        CheckPanelCatalog();
        Require(generation == reload_seq_ && !connect_seq_ && !Exists("generic-candidate"));
        connect_seq_ = seq;
        choice_ = row.source + "\n";
        panel_choice_ = "CONNECT|" + std::to_string(index) + "|" + row.sha256 + "\n";
        PanelEvent(seq);
    }
    bool ConnectReady(std::uint32_t seq, const PanelRow& row) {
        if (!Exists(Leaf("panel-ack-",seq).c_str())) return false;
        CheckPanelCatalog();
        const auto hash = PanelHash(Read("generic-candidate",generic_effect::Candidate::limit));
        Require(PanelAck(seq,hash));
        panel_selected_ack_ = panel_ack_;
        Select(hash);
        const auto& s = generic_selection;
        Require(row.name == s.name && row.version == s.version && row.match == s.match &&
                row.source == candidate_->Original() && row.sha256 == s.sha256 &&
                std::strcmp(s.match,calibration_match) && generic_source_.Capture(s));
        GenericEvidence("generic-before",false);
        Save("generic-selection", panel_choice_);
        const auto shell = GenericSlot();
        const auto connect = reinterpret_cast<generic_effect::Connect>(
            const_cast<void*>(shell.functions.at("_AEHL_GenericConnect")));
        slot_->Verify();
        CheckCandidate();
        Require(Guard() && Dispatch(panel_session_,"POLL",0,"") == "WAIT" &&
                generic_source_.Check() && generic_source_.Image(false) && Guard());
        Save("generic-started", std::string(calibration_build)+"\n");
        DiagnosticStage("panel-connect");
        Require(ObservationAllowed() && connect(&s));
        GenericEvidence("generic-connected",true);
        return true;
    }
    bool Bound(const PanelRow& row) {
        CheckCandidate();
        slot_->Verify();
        const auto state = GenericState();
        return state.phase == 2 && !state.failures && row.sha256 == generic_selection.sha256 &&
               row.source == candidate_->Original() && GenericImage() &&
               Count() == generic_count_ && Match(generic_key_) == calibration_match &&
               Name(generic_key_) == calibration_name && ObservationAllowed();
    }
    AEGP_LayerH PanelLayer(PanelTarget target, bool applied) {
        DiagnosticStage("panel-layer");
        Require(target.comp == 1 && (target.layer == 15 || target.layer == 17));
        Suite<AEGP_ItemSuite9> items{kAEGPItemSuite,kAEGPItemSuiteVersion9};
        Suite<AEGP_LayerSuite9> layers{kAEGPLayerSuite,kAEGPLayerSuiteVersion9};
        const auto* i = items.value;
        const auto* l = layers.value;
        AEGP_ItemH item = nullptr;
        AEGP_CompH comp = nullptr, parent = nullptr;
        AEGP_LayerH selected = nullptr, wanted = nullptr;
        A_long id = 0, count = -1;
        Require(i->AEGP_GetActiveItem && i->AEGP_GetItemID && comp_.value->AEGP_GetCompFromItem &&
                l->AEGP_GetCompNumLayers && l->AEGP_GetActiveLayer && l->AEGP_GetLayerParentComp &&
                l->AEGP_GetCompLayerByIndex && l->AEGP_GetLayerID && l->AEGP_GetLayerFlags &&
                l->AEGP_GetLayerObjectType && l->AEGP_IsLayerVideoReallyOn &&
                !i->AEGP_GetActiveItem(&item) && item && !i->AEGP_GetItemID(item,&id) && id == target.comp &&
                !comp_.value->AEGP_GetCompFromItem(item,&comp) && comp &&
                !l->AEGP_GetCompNumLayers(comp,&count) && count == 2);
        for (int j=0;j<2;++j) {
            AEGP_LayerH layer = nullptr;
            AEGP_LayerIDVal layer_id = 0;
            A_long effects = -1;
            Require(!l->AEGP_GetCompLayerByIndex(comp,j,&layer) && layer &&
                    !l->AEGP_GetLayerID(layer,&layer_id) && layer_id == (j ? 15 : 17) &&
                    !effect_.value->AEGP_GetLayerNumEffects(layer,&effects) &&
                    effects == (applied && layer_id == target.layer ? 1 : 0));
            if (layer_id == target.layer) wanted = layer;
        }
        AEGP_LayerFlags flags = 0;
        AEGP_ObjectType type{};
        A_Boolean video = FALSE;
        Require(wanted && !l->AEGP_GetLayerParentComp(wanted,&parent) && parent == comp &&
                !l->AEGP_GetLayerObjectType(wanted,&type) && type == AEGP_ObjectType_AV &&
                !l->AEGP_GetLayerFlags(wanted,&flags) && (flags & AEGP_LayerFlag_VIDEO_ACTIVE) &&
                !(flags & (AEGP_LayerFlag_LOCKED | AEGP_LayerFlag_NULL_LAYER | AEGP_LayerFlag_ADJUSTMENT_LAYER)) &&
                !l->AEGP_IsLayerVideoReallyOn(wanted,&video) && video);
        // Per AEGP_LayerSuite9, non-null only with exactly one selected layer.
        if (!applied) Require(!l->AEGP_GetActiveLayer(&selected) && selected == wanted);
        return wanted;
    }
    bool Selected(PanelTarget target) {
        return PanelScene(target) == panel_revision_ && PanelLayer(target,false) && ObservationAllowed();
    }
    void Authorize(std::uint32_t seq, PanelTarget target) {
        Require(!apply_seq_ && Selected(target));
        panel_target_ = target;
        apply_seq_ = seq;
        PanelEvent(seq);
    }
    bool Approved(std::uint32_t seq) {
        return seq == apply_seq_ && PanelAck(seq, PanelHash(generic_request_));
    }
    bool Apply(PanelTarget target) {
        Require(!panel_attempted_ && !reference_ && Approved(apply_seq_) && Guard());
        panel_attempted_ = true;
        CheckCandidate();
        slot_->Verify();
        Require(GenericImage() && Match(generic_key_) == calibration_match &&
                Dispatch(panel_session_,"POLL",0,"") == "WAIT" &&
                PanelScene(target) == panel_revision_);
        const auto selected = PanelLayer(target,false);
        DiagnosticStage("panel-final-authorization");
        Require(ObservationAllowed() && cleanup_ok && Read("request") == generic_request_ &&
                panel_file_->Hash() == panel_sha_ && Approved(apply_seq_));
        DiagnosticStage("panel-apply");
        Require(ObservationAllowed());
        diagnostic_host_error = effect_.value->AEGP_ApplyEffect(plugin_id,selected,generic_key_,&reference_);
        diagnostic_host_error_known = true;
        Require(!diagnostic_host_error && reference_ && Reverse() == generic_key_ && Dispose());
        return true;
    }
    bool Applied(PanelTarget target) {
        Require(panel_attempted_ && !reference_ && ObservationAllowed() && panel_file_->Hash() == panel_sha_);
        VerifyProjectPath();
        const auto selected = PanelLayer(target,true);
        Require(!effect_.value->AEGP_GetLayerEffectByIndex(plugin_id,selected,0,&reference_) &&
                reference_ && Reverse() == generic_key_);
        {
            Suite<AEGP_StreamSuite6> streams{kAEGPStreamSuite,kAEGPStreamSuiteVersion6};
            A_long params = -1;
            Require(streams.value->AEGP_GetEffectNumParamStreams &&
                    !streams.value->AEGP_GetEffectNumParamStreams(reference_,&params) &&
                    params > 0 && params <= 1024 && static_cast<unsigned>(params) == GenericState().params);
        }
        Require(Dispose());
        GenericEvidence("generic-after",true);
        panel_after_ = PanelScene(target,true);
        return panel_after_ > panel_revision_ && ObservationAllowed() && cleanup_ok;
    }
    bool PollPanel() {
        const auto now = MonotonicMillis();
        if (now < panel_next_) return false;
        panel_next_ = now + 250;
        if (panel_->Poll(*this)) return false;
        DiagnosticStage("panel-confirm");
        Require(ObservationAllowed() && cleanup_ok && panel_file_->Hash() == panel_sha_ &&
                PanelScene(panel_target_,true) == panel_after_ && PanelLayer(panel_target_,true));
        Save("panel-applied",std::string("AEHL-PANEL-APPLIED-1\nbuild=")+calibration_build+
            "\npid="+std::to_string(getpid())+"\nbirth="+std::to_string(Birth())+
            "\nkey="+std::to_string(generic_key_)+"\ncomp_id="+std::to_string(panel_target_.comp)+
            "\nlayer_id="+std::to_string(panel_target_.layer)+"\nseq="+std::to_string(apply_seq_)+
            "\nrevision_before="+std::to_string(panel_revision_)+"\nrevision_after="+std::to_string(panel_after_)+
            "\nsha256="+generic_selection.sha256+"\nproject_sha256="+panel_sha_+"\n");
        return true;
    }
    bool PanelUnknown() const {
        return panel_attempted_ || (panel_ && panel_->Unknown());
    }
    void StopPanel() noexcept {
        const auto original = diagnostic_stage;
        try {
            if (panel_open_ && MainThread() && SameProject())
                Dispatch(panel_session_,"CANCEL",0,"");
        } catch (...) {}
        diagnostic_stage = original;
    }
