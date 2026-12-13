use after_effects::sys::{AEGP_GlobalRefcon, AEGP_IdleRefcon, AEGP_PluginID, SPBasicSuite};
use std::cell::RefCell;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::PathBuf;

#[cfg(aehl_selected_admission)]
mod admission;
mod bridge;
mod diagnostic;
mod identity;
#[cfg(aehl_mfr)]
mod mfr;
mod sdk;

unsafe extern "C" {
    fn AEHotLoader_ProcessBirth() -> u64;
    fn arc4random_buf(buf: *mut std::ffi::c_void, size: usize);
}

fn log_line(message: &str) {
    if let Ok(mut file) = OpenOptions::new()
        .create(true)
        .append(true)
        .open("/tmp/ae-hot-loader-agent.log")
    {
        let _ = writeln!(file, "{message}");
    }
}

fn bridge_dir() -> Option<PathBuf> {
    Some(
        PathBuf::from(std::env::var_os("HOME")?)
            .join("Library/Application Support/AE Hot Loader/bridge"),
    )
}

struct Agent {
    host: sdk::Host,
    dir: PathBuf,
    owner: PathBuf,
    birth: u64,
    token: String,
    last: Option<diagnostic::Wake>,
    evidence: Option<PathBuf>,
    reference: Option<String>,
    #[cfg(aehl_selected_admission)]
    admission_consumed: bool,
    #[cfg(aehl_mfr)]
    render: mfr::State,
}

impl Agent {
    fn new(host: sdk::Host) -> Option<Self> {
        let birth = unsafe { AEHotLoader_ProcessBirth() };
        let pid = std::process::id();
        if birth == 0 {
            return None;
        }
        let dir = bridge_dir()?;
        fs::create_dir_all(&dir).ok()?;
        let mut random = [0u8; 16];
        unsafe { arc4random_buf(random.as_mut_ptr().cast(), random.len()) };
        let session = u128::from_be_bytes(random);
        let token = format!(
            "{pid}:{birth}:{session:032x}:{}:{}:{}:{}:{}:{}",
            identity::BUILD_ID,
            identity::COMMIT,
            identity::SOURCE_CLEAN,
            identity::TARGET,
            identity::VERSION,
            identity::LOADER_PATH_ID
        );
        // A second image in this exact process invalidates both registrations.
        // No discovery by looking for the first file or by polling other PIDs.
        let owner = dir.join(format!("diagnostic-{pid}-{birth}.owner"));
        let (last, reference) = diagnostic::during_startup(&dir, || {
            if diagnostic::create_record(&owner, &token).is_err() {
                let _ = diagnostic::create_record(&owner.with_extension("conflict"), "duplicate");
                return None;
            }
            // The only file capture happens during validation Agent startup.
            // A failure stays visible to the selected panel; never retry in idle.
            #[cfg(aehl_selected_reference)]
            let reference =
                Some(identity::selected_reference().unwrap_or_else(|| "UNAVAILABLE".to_owned()));
            #[cfg(not(aehl_selected_reference))]
            let reference = None;
            Some(reference)
        })?;
        let evidence = std::env::var_os("AEHL_DIAGNOSTIC_EVIDENCE").map(PathBuf::from);
        Some(Self {
            host,
            dir,
            owner,
            birth,
            token,
            last,
            evidence,
            reference,
            #[cfg(aehl_selected_admission)]
            admission_consumed: false,
            #[cfg(aehl_mfr)]
            render: mfr::State::Idle,
        })
    }

    fn owns_session(&self) -> bool {
        (unsafe { AEHotLoader_ProcessBirth() == self.birth })
            && matches!(
                self.owner.with_extension("conflict").try_exists(),
                Ok(false)
            )
            && fs::read_to_string(&self.owner).is_ok_and(|s| s == format!("{}\n", self.token))
    }

    fn poll(&mut self) {
        #[cfg(aehl_selected_admission)]
        if self.admission_consumed {
            return;
        }
        #[cfg(aehl_mfr)]
        if mfr::poll(self) {
            return;
        }
        // Legacy collectors may still request read-only v1 metadata. No v2
        // request or reply is ever routed through those shared filenames.
        if self.evidence.is_none() {
            bridge::process_request(&self.dir);
        }
        let Some(signal) = diagnostic::wake(&self.dir) else {
            return;
        };
        if self.last.as_ref() == Some(&signal) {
            return;
        }
        self.last = Some(signal);
        let execute = |script: &str| {
            if !self.owns_session() {
                return None;
            }
            self.host.execute(script)
        };
        let completed = match &self.reference {
            Some(receipt) => diagnostic::exchange_local_selected(&self.token, receipt, execute),
            None => diagnostic::exchange_local(&self.token, execute),
        };
        #[cfg(aehl_selected_admission)]
        let completed = completed.filter(|id| admission::run(self, id));
        if let Some(id) = completed
            && self.owns_session()
            && let Some(folder) = &self.evidence
        {
            let mut response = format!("{id}|{}", self.token);
            if let Some(receipt) = &self.reference {
                response.push('|');
                response.push_str(receipt);
            }
            #[cfg(not(any(aehl_mfr, aehl_selected_admission)))]
            let _ = diagnostic::create_record(&folder.join("completed.txt"), &response);
            #[cfg(aehl_selected_admission)]
            let _ = diagnostic::publish_record(folder, "completed.tmp", "completed.txt", &response);
            #[cfg(aehl_mfr)]
            if diagnostic::publish_record(folder, "completed.tmp", "completed.txt", &response)
                .is_ok()
            {
                if self.reference.is_some()
                    && folder == std::path::Path::new(env!("AEHL_MFR_CONTROL"))
                {
                    self.render = mfr::State::Pending(id, std::time::Instant::now());
                }
            }
        }
    }
}

// Only the native main thread owns this state. A nested idle call during
// ExecuteScript must never borrow the same Agent mutably a second time.
thread_local! { static AGENT: RefCell<Option<Agent>> = const {RefCell::new(None)}; }

unsafe extern "C" fn idle(_: AEGP_GlobalRefcon, _: AEGP_IdleRefcon, sleep: *mut i32) -> i32 {
    std::panic::catch_unwind(|| {
        AGENT.with(|slot| {
            if let Ok(mut guard) = slot.try_borrow_mut()
                && let Some(agent) = guard.as_mut()
            {
                if let Some(ms) = unsafe { sleep.as_mut() } {
                    *ms = (*ms).min(250);
                }
                agent.poll();
            }
        });
        0
    })
    .unwrap_or(1)
}

/// # Safety
/// The AE host supplies the public SPBasicSuite and writable global refcon
/// using the AEGP entry-point ABI. No pointers to Rust objects cross the ABI.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn EntryPointFunc(
    basic: *const SPBasicSuite,
    major: i32,
    minor: i32,
    id: AEGP_PluginID,
    global: *mut AEGP_GlobalRefcon,
) -> i32 {
    let mut registered = false;
    let _ = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
        if basic.is_null() || global.is_null() {
            return None;
        }
        unsafe { *global = std::ptr::null_mut() };
        log_line(&format!(
            "agent start build={} AE API {major}.{minor}, plugin_id={id}",
            identity::BUILD_ID
        ));
        log_line(identity::JSON);
        let agent = Agent::new(sdk::Host { basic, id })?;
        agent.host.register(Some(idle), || registered = true)?;
        AGENT.with(|slot| {
            // Hold the slot across publication. Even a nested idle cannot
            // consume a wake until the fully prepared state is installed.
            let mut state = slot.try_borrow_mut().ok()?;
            if state.is_some() || !agent.owns_session() {
                return None;
            }
            if let Some(folder) = &agent.evidence {
                diagnostic::publish_owner(folder, &agent.token).ok()?;
            }
            *state = Some(agent);
            Some(())
        })?;
        log_line("idle hook registered; diagnostics only, broad scanning disabled");
        Some(())
    }));
    // Once registered, AE may retain the callback address even if suite
    // release or publication fails. An empty slot keeps that hook inert.
    i32::from(!registered)
}
