//! Standalone offline fixture. A private temporary root is one test epoch.
//! A/B are injected identities, not an AE process-discovery mechanism.
//! All parties cooperate; no untrusted filesystem or power-loss guarantees.
#[allow(dead_code)]
#[path = "request_addressing.rs"]
mod addressing;
#[path = "../agent/src/bridge.rs"]
mod bridge;

use addressing::{Instance, Outcome, Reply, Request, State, store};
use std::fs;
use std::io::{self, Read};
use std::num::NonZeroU64;
use std::path::Path;

mod identity {
    pub const BUILD_ID: &str = "test-panel-1";
    pub const COMMIT: &str = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
    pub const SOURCE_CLEAN: &str = "true";
    pub const TARGET: &str = "aarch64-apple-darwin";
    pub const VERSION: &str = "0.1.0";
    pub const LOADER_PATH_ID: &str = "diagnostics-only-v1";
    pub const JSON: &str = r#"{"build_id":"test-panel-1"}"#;
}
fn log_line(message: &str) {
    eprintln!("{message}");
}

const EPOCH: NonZeroU64 = NonZeroU64::MIN;
// This fixture never selects or loads an effect.
const NO_MODULE: [u8; 32] = [0; 32];

fn publish(ledger: &Path, dir: &Path, target: Instance, id: &str) -> io::Result<()> {
    let temp = dir.join(format!("request.{id}.tmp"));
    let text = fs::read_to_string(&temp)?;
    let prefix = format!("version=1\ncommand=get_build_identity\nrequest_id={id}\ntimestamp=");
    if text.len() > 4096
        || text
            .strip_prefix(&prefix)
            .and_then(|s| s.strip_suffix('\n'))
            .and_then(|s| s.parse::<u64>().ok())
            .is_none()
    {
        return Err(io::Error::other("Only diagnostic requests are allowed"));
    }
    let request = dir.join("request.txt");
    let seen = ledger.join(id);
    if request.try_exists()? || seen.try_exists()? {
        return Err(io::Error::other("Bridge busy or reused request ID"));
    }
    let ticket = if ledger.try_exists()? {
        store::transact(ledger, EPOCH, |m| m.submit(target, NO_MODULE))?
            .ok_or_else(|| io::Error::other("Bridge busy"))?
    } else {
        store::provision(ledger, EPOCH, target, NO_MODULE)?
    };
    // Bind the unmodified JSX request to the durable sequence. Never reuse a
    // panel ID, including when the mock clock and random source repeat.
    fs::create_dir(&seen)?;
    fs::write(seen.join("sequence"), ticket.id.to_le_bytes())?;
    fs::write(seen.join("original"), text)?;
    fs::rename(temp, request)
}

fn valid_id(id: &str) -> bool {
    !id.is_empty() && id.len() <= 128 && id.bytes().all(|b| b.is_ascii_digit() || b == b'-')
}

fn serve(ledger: &Path, dir: &Path, ticket: Request) -> io::Result<bool> {
    let request = dir.join("request.txt");
    let text = match fs::read_to_string(&request) {
        Ok(text) => text,
        Err(e) if e.kind() == io::ErrorKind::NotFound => return Ok(false),
        Err(e) => return Err(e),
    };
    let Some(id) = text
        .lines()
        .find_map(|line| line.strip_prefix("request_id="))
        .filter(|id| valid_id(id))
    else {
        return Ok(false);
    };
    let seen = ledger.join(id);
    if !seen.try_exists()?
        || fs::read(seen.join("sequence"))? != ticket.id.to_le_bytes()
        || fs::read_to_string(seen.join("original"))? != text
        || !store::transact(ledger, EPOCH, |m| m.claim(ticket.target, NO_MODULE, ticket))?
    {
        return Ok(false);
    }
    // Only the committed claimant runs the shipped handler. Stage its exact
    // reply privately until the completion record has also been committed.
    let staged = seen.join("request.txt");
    fs::rename(request, &staged)?;
    if fs::read_to_string(staged)? != text {
        return Err(io::Error::other("Request changed during claim"));
    }
    bridge::process_request(&seen);
    let reply = seen.join("response.txt");
    if !fs::read_to_string(&reply)?
        .starts_with(&format!("version=1\nrequest_id={id}\nstatus=success\n"))
    {
        return Err(io::Error::other("Diagnostic handler failed"));
    }
    store::transact(ledger, EPOCH, |m| {
        m.finish(ticket.target, ticket, Outcome::Applied)
    })?
    .ok_or_else(|| io::Error::other("Lost diagnostic claim"))?;
    let temp = dir.join("response.tmp");
    fs::copy(reply, &temp)?;
    fs::rename(temp, dir.join("response.txt"))?;
    Ok(true)
}

fn main() -> io::Result<()> {
    let args: Vec<_> = std::env::args().collect();
    let [_, root, session, op, rest @ ..] = args.as_slice() else {
        return Err(io::ErrorKind::InvalidInput.into());
    };
    let sid = match session.as_str() {
        "A" => 1u32,
        "B" => 2,
        _ => return Err(io::ErrorKind::InvalidInput.into()),
    };
    let target = Instance {
        pid: sid.try_into().unwrap(),
        birth: NonZeroU64::MIN,
        session: u64::from(sid).try_into().unwrap(),
        agent_build: NonZeroU64::MIN,
    };
    let dir = Path::new(root).join(session);
    let ledger = Path::new(root).join("ledger");
    let id = match rest {
        [] if op == "serve" => "",
        [id] if valid_id(id) => id,
        _ => return Err(io::ErrorKind::InvalidInput.into()),
    };
    if op == "publish" {
        return publish(&ledger, &dir, target, id);
    }
    let current = if ledger.try_exists()? {
        Some(store::transact(&ledger, EPOCH, |m| m.state())?)
    } else {
        None
    };
    let active = match current {
        Some(State::InFlight(r)) if r.target == target => Some(r),
        _ => None,
    };
    if op == "serve" {
        let answered = match active {
            Some(ticket) => serve(&ledger, &dir, ticket)?,
            None => false,
        };
        println!("{}", if answered { "answered" } else { "ignored" });
        return Ok(());
    }
    let ticket = active.ok_or_else(|| io::Error::other("No active diagnostic"))?;
    let seen = ledger.join(id);
    if fs::read(seen.join("sequence"))? != ticket.id.to_le_bytes() {
        return Err(io::Error::other("Stale diagnostic"));
    }
    if op == "timeout" {
        return store::transact(&ledger, EPOCH, |m| m.timeout(ticket));
    }
    if op != "accept" {
        return Err(io::ErrorKind::InvalidInput.into());
    }
    let response = dir.join("response.txt");
    let mut bytes = Vec::new();
    io::stdin().take(16385).read_to_end(&mut bytes)?;
    if bytes.len() > 16384
        || fs::read(seen.join("response.txt"))? != bytes
        || fs::read(&response)? != bytes
    {
        return Err(io::Error::other("Unverified diagnostic response"));
    }
    fs::remove_file(response)?;
    if !store::transact(&ledger, EPOCH, |m| {
        m.accept(Reply {
            request: ticket,
            sender: target,
            outcome: Outcome::Applied,
        })
    })? {
        return Err(io::Error::other("Diagnostic no longer active"));
    }
    Ok(())
}
