// Exercise the production exchange over stdio, using Node as the JSX host.
#[allow(dead_code)]
#[path = "../agent/src/diagnostic.rs"]
mod diagnostic;

use std::fmt::Write as _;
use std::io::{self, BufRead, Write as _};

fn main() -> io::Result<()> {
    let mut args = std::env::args().skip(1);
    let id = args.next().expect("request ID");
    let token = args.next().expect("agent token");
    let local = match args.next().as_deref() {
        None => false,
        Some("local") => true,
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
    let result = if local {
        diagnostic::exchange_local(&token, execute).is_some()
    } else {
        diagnostic::exchange(&id, &token, execute)
    };
    if !result {
        std::process::exit(1);
    }
    Ok(())
}
