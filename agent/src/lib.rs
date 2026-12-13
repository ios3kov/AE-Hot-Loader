use after_effects::sys::{AEGP_GlobalRefcon, AEGP_IdleRefcon, AEGP_PluginID, SPBasicSuite};
use std::cell::RefCell;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::os::unix::fs::OpenOptionsExt;
use std::path::{Path, PathBuf};

mod bridge;
mod diagnostic;
mod identity;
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

fn create(path: &Path, text: &str) -> std::io::Result<()> {
    let mut file = OpenOptions::new()
        .create_new(true)
        .write(true)
        .mode(0o600)
        .open(path)?;
    writeln!(file, "{text}")?;
    file.sync_all()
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
        if create(&owner, &token).is_err() {
            let _ = create(&owner.with_extension("conflict"), "duplicate");
            return None;
        }
        let evidence = std::env::var_os("AEHL_DIAGNOSTIC_EVIDENCE").map(PathBuf::from);
        if let Some(folder) = &evidence {
            create(&folder.join("owner.txt"), &token).ok()?;
        }
        // The only file capture happens during validation Agent startup.
        // A failure stays visible to the selected panel; never retry in idle.
        #[cfg(aehl_selected_reference)]
        let reference =
            Some(identity::selected_reference().unwrap_or_else(|| "UNAVAILABLE".to_owned()));
        #[cfg(not(aehl_selected_reference))]
        let reference = None;
        let last = diagnostic::wake(&dir);
        Some(Self {
            host,
            dir,
            owner,
            birth,
            token,
            last,
            evidence,
            reference,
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
        if let Some(id) = completed
            && self.owns_session()
            && let Some(folder) = &self.evidence
        {
            let mut response = format!("{id}|{}", self.token);
            if let Some(receipt) = &self.reference {
                response.push('|');
                response.push_str(receipt);
            }
            let _ = create(&folder.join("completed.txt"), &response);
        }
    }
}

// Only the native main thread owns this state. A nested idle call during
// ExecuteScript must never borrow the same Agent mutably a second time.
thread_local! { static AGENT: RefCell<Option<Agent>> = const {RefCell::new(None)}; }

unsafe extern "C" fn idle(_: AEGP_GlobalRefcon, _: AEGP_IdleRefcon, sleep: *mut i32) -> i32 {
    std::panic::catch_unwind(|| {
        if let Some(ms) = unsafe { sleep.as_mut() } {
            *ms = (*ms).min(250);
        }
        AGENT.with(|slot| {
            if let Ok(mut guard) = slot.try_borrow_mut()
                && let Some(agent) = guard.as_mut()
            {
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
    std::panic::catch_unwind(|| {
        if basic.is_null() || global.is_null() {
            return 1;
        }
        unsafe { *global = std::ptr::null_mut() };
        log_line(&format!(
            "agent start build={} AE API {major}.{minor}, plugin_id={id}",
            identity::BUILD_ID
        ));
        log_line(identity::JSON);
        let Some(agent) = Agent::new(sdk::Host { basic, id }) else {
            return 1;
        };
        if agent.host.register(Some(idle)).is_none() {
            return 1;
        }
        AGENT.with(|slot| slot.replace(Some(agent)));
        log_line("idle hook registered; diagnostics only, broad scanning disabled");
        0
    })
    .unwrap_or(1)
}
