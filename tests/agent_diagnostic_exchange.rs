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

fn main() -> io::Result<()> {
    let mut args = std::env::args().skip(1);
    let id = args.next().expect("request ID");
    let token = args.next().expect("agent token");
    if id == "wake-fixture" {
        assert!(args.next().is_none());
        return check_wake_fixture(Path::new(&token));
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
