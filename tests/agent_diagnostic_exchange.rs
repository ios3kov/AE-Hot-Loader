// Exercise the production exchange over stdio, using Node as the JSX host.
#[allow(dead_code)]
#[path = "../agent/src/diagnostic.rs"]
mod diagnostic;

use std::fmt::Write as _;
use std::fs::{self, File};
use std::io::{self, BufRead, Write as _};
use std::path::Path;
use std::time::{Duration, UNIX_EPOCH};

fn check_wake_fixture(directory: &Path) -> io::Result<()> {
    let path = directory.join("diagnostic.wake");
    let initial = diagnostic::wake(directory).expect("valid panel wake");
    assert_eq!(diagnostic::wake(directory).as_ref(), Some(&initial));
    let modified = UNIX_EPOCH + Duration::from_secs(1_700_000_000);
    File::open(&path)?.set_modified(modified)?;
    let rewritten = diagnostic::wake(directory).expect("same ID, new modification time");
    assert_ne!(initial, rewritten);
    assert_eq!(diagnostic::wake(directory).as_ref(), Some(&rewritten));
    let replacement = directory.join("replacement");
    fs::copy(&path, &replacement)?;
    File::open(&replacement)?.set_modified(modified)?;
    fs::rename(&replacement, &path)?;
    assert_ne!(diagnostic::wake(directory).expect("replacement wake"), rewritten);
    fs::write(&path, b"1000-1-123\n")?;
    assert!(diagnostic::wake(directory).is_some(), "legacy variable-length wake");
    for malformed in [b"1000-1-123\n45\n".as_slice(), b"1000-1-123", b"1000-1-"] {
        fs::write(&path, malformed)?;
        assert!(diagnostic::wake(directory).is_none());
    }
    Ok(())
}

fn check_startup_wake(directory: &Path) -> io::Result<()> {
    let path = directory.join("diagnostic.wake");
    fs::write(&path, b"1000-1-123\n")?;
    let stale = diagnostic::wake(directory).expect("existing wake");
    let (baseline, ready) =
        diagnostic::during_startup(directory, || Some("prepared")).expect("startup succeeds");
    assert_eq!(ready, "prepared");
    assert_eq!(baseline, Some(stale));
    assert_eq!(diagnostic::wake(directory), baseline, "old signal must not be replayed");
    let (baseline, _) = diagnostic::during_startup(directory, || {
        fs::write(&path, b"1001-1-124\n").unwrap();
        Some(())
    })
    .expect("startup succeeds");
    assert_ne!(diagnostic::wake(directory), baseline, "early signal lost during startup");
    fs::remove_file(&path)?;
    let (empty, _) = diagnostic::during_startup(directory, || {
        fs::write(&path, b"1002-1-125\n").unwrap();
        Some(())
    })
    .expect("startup succeeds without an initial wake");
    assert_eq!(empty, None);
    assert!(diagnostic::wake(directory).is_some());
    assert!(diagnostic::during_startup(directory, || None::<()>).is_none());
    #[cfg(target_os = "macos")]
    check_owner_publication(directory)?;
    Ok(())
}

#[cfg(target_os = "macos")]
fn check_owner_publication(directory: &Path) -> io::Result<()> {
    use std::os::unix::fs::MetadataExt;

    let success = directory.join("owner-success");
    fs::create_dir(&success)?;
    let owner = success.join("owner.txt");
    diagnostic::publish_owner(&success, "owned-token")?;
    assert_eq!(fs::read(&owner)?, b"owned-token\n");
    let info = fs::metadata(&owner)?;
    assert_eq!(info.mode() & 0o777, 0o600);
    assert!(!success.join("owner.tmp").exists());
    assert!(diagnostic::publish_owner(&success, "another-token").is_err());
    assert_eq!(fs::read(&owner)?, b"owned-token\n");
    assert_eq!(fs::metadata(&owner)?.ino(), info.ino());

    let occupied = directory.join("owner-occupied");
    fs::create_dir(&occupied)?;
    let temp = occupied.join("owner.tmp");
    fs::write(&temp, b"foreign temporary")?;
    assert!(diagnostic::publish_owner(&occupied, "owned-token").is_err());
    assert_eq!(fs::read(&temp)?, b"foreign temporary");
    assert!(!occupied.join("owner.txt").exists());
    Ok(())
}

fn main() -> io::Result<()> {
    let mut args = std::env::args().skip(1);
    let id = args.next().expect("request ID");
    let token = args.next().expect("agent token");
    if id == "wake-fixture" {
        assert!(args.next().is_none());
        return check_wake_fixture(Path::new(&token));
    }
    if id == "startup-wake-fixture" {
        assert!(args.next().is_none());
        return check_startup_wake(Path::new(&token));
    }
    let mut selected = None;
    let local = match args.next().as_deref() {
        None => false,
        Some("local") => true,
        Some("local-selected") => {
            selected = Some(args.next().expect("selected reference receipt"));
            true
        }
        Some("local-wake") => {
            let directory = args.next().expect("bridge directory");
            if diagnostic::wake(Path::new(&directory)).is_none() {
                std::process::exit(1);
            }
            true
        }
        _ => panic!("unknown test mode"),
    };
    assert!(args.next().is_none());
    let mut input = io::stdin().lock();
    let mut output = io::stdout().lock();
    let execute = |script: &str| {
        let mut hex = String::with_capacity(script.len() * 2);
        for byte in script.as_bytes() {
            write!(&mut hex, "{byte:02x}").ok()?;
        }
        writeln!(output, "{hex}").ok()?;
        output.flush().ok()?;
        let mut reply = String::new();
        if input.read_line(&mut reply).ok()? == 0 {
            return None;
        }
        Some(reply.trim_end_matches(['\r', '\n']).to_owned())
    };
    let result = if let Some(receipt) = selected {
        diagnostic::exchange_local_selected(&token, &receipt, execute).is_some()
    } else if local {
        diagnostic::exchange_local(&token, execute).is_some()
    } else {
        diagnostic::exchange(&id, &token, execute)
    };
    if !result {
        std::process::exit(1);
    }
    Ok(())
}
