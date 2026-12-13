//! Local experiment only. Every participant uses the same private directory,
//! stable file and epoch. No hostile replacement, rollback or power-loss model.
//! Never create on resume. A torn or corrupt record stops the experiment.

use super::*;
use std::fs::{self, File, TryLockError};
use std::io::{self, Read, Seek, Write};
use std::path::Path;
use std::time::{Duration, Instant};

const PAYLOAD: usize = 81;
const SIZE: usize = PAYLOAD + 4;
const PENDING: &str = "write.pending";
const INVALID: io::ErrorKind = io::ErrorKind::InvalidData;

// Only for provisioning a new, unique workspace before starting workers.
// The directory survives even if its state file goes missing.
pub fn provision(
    dir: &Path,
    epoch: NonZeroU64,
    target: Instance,
    module: [u8; 32],
) -> io::Result<Request> {
    fs::create_dir(dir)?;
    let mut file = File::create_new(dir.join("record"))?;
    let mut model = Coordinator::new(epoch);
    let request = model.submit(target, module).unwrap();
    persist(dir, &mut file, &encode(&model)?, |_| Ok(()))?;
    Ok(request)
}

// The closure must only advance the model. Act on a claim *after* Ok(true).
// In particular, even a failed write/sync never grants permission to act.
pub fn transact<T>(
    dir: &Path,
    epoch: NonZeroU64,
    update: impl FnOnce(&mut Coordinator) -> T,
) -> io::Result<T> {
    transact_with_hook(dir, epoch, update, |_| Ok(()))
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Stage {
    BeforeWrite,
    PartialWrite,
    BeforeSync,
    AfterSync,
}

// The test hook may interrupt the real write path while the lock is held.
// Returning an error at BeforeSync simulates a failed sync, not an OS fault.
pub fn transact_with_hook<T>(
    dir: &Path,
    epoch: NonZeroU64,
    update: impl FnOnce(&mut Coordinator) -> T,
    hook: impl FnMut(Stage) -> io::Result<()>,
) -> io::Result<T> {
    let mut file = File::options()
        .read(true)
        .write(true)
        .open(dir.join("record"))?;
    let start = Instant::now();
    loop {
        match file.try_lock() {
            Ok(()) => break,
            Err(TryLockError::WouldBlock) if start.elapsed() < Duration::from_secs(2) => {
                std::thread::sleep(Duration::from_millis(1))
            }
            Err(e) => return Err(e.into()),
        }
    }
    if dir.join(PENDING).try_exists()? || file.metadata()?.len() != SIZE as u64 {
        return Err(INVALID.into());
    }
    let mut bytes = [0; SIZE];
    file.read_exact(&mut bytes)?;
    let mut model = decode(&bytes, epoch).ok_or(INVALID)?;
    let result = update(&mut model);
    let next = encode(&model)?;
    if bytes != next {
        persist(dir, &mut file, &next, hook)?;
    }
    Ok(result)
}

// A valid checksum alone cannot prove sync succeeded. Leave the marker on
// every interrupted write, even if the old or new record still decodes.
// Only the writer may remove it, after sync and before reporting success.
fn persist(
    dir: &Path,
    file: &mut File,
    bytes: &[u8; SIZE],
    mut hook: impl FnMut(Stage) -> io::Result<()>,
) -> io::Result<()> {
    let pending = dir.join(PENDING);
    File::create_new(&pending)?;
    file.rewind()?;
    hook(Stage::BeforeWrite)?;
    file.write_all(&bytes[..PAYLOAD])?;
    hook(Stage::PartialWrite)?;
    file.write_all(&bytes[PAYLOAD..])?;
    hook(Stage::BeforeSync)?;
    file.sync_all()?;
    fs::remove_file(pending)?;
    // The commit is visible even if the caller never receives the result.
    hook(Stage::AfterSync)
}

// CRC-32 detects accidental damage; it does not authenticate a writer.
fn checksum(bytes: &[u8]) -> [u8; 4] {
    let mut crc = !0u32;
    for &byte in bytes {
        crc ^= u32::from(byte);
        for _ in 0..8 {
            crc = if crc & 1 == 0 {
                crc >> 1
            } else {
                (crc >> 1) ^ 0xedb88320
            };
        }
    }
    (!crc).to_le_bytes()
}

// One slot. The full ticket is common to both parties. Store phase, claim
// and terminal outcome together, never infer "unclaimed" from missing data.
fn encode(model: &Coordinator) -> io::Result<[u8; SIZE]> {
    let (request, phase) = match model.state {
        State::InFlight(r) => (r, 0),
        State::Unknown(r) => (r, 4),
        State::Confirmed(reply) => (reply.request, 8),
        State::Cancelled(r) => (r, 12),
        State::Idle => return Err(INVALID.into()),
    };
    let status = match model.agent {
        AgentState::Unclaimed => 0,
        AgentState::Running => 1,
        AgentState::Finished(reply) => match reply.outcome {
            Outcome::Applied => 2,
            Outcome::Rejected => 3,
        },
    };
    let mut b = [0; SIZE];
    b[..4].copy_from_slice(b"ADR1");
    b[4..12].copy_from_slice(&request.epoch.get().to_le_bytes());
    b[12..20].copy_from_slice(&request.id.to_le_bytes());
    b[20..24].copy_from_slice(&request.target.pid.get().to_le_bytes());
    b[24..32].copy_from_slice(&request.target.birth.get().to_le_bytes());
    b[32..40].copy_from_slice(&request.target.session.get().to_le_bytes());
    b[40..48].copy_from_slice(&request.target.agent_build.get().to_le_bytes());
    b[48..80].copy_from_slice(&request.module_sha256);
    b[PAYLOAD - 1] = phase + status;
    let crc = checksum(&b[..PAYLOAD]);
    b[PAYLOAD..].copy_from_slice(&crc);
    Ok(b)
}

fn decode(b: &[u8; SIZE], epoch: NonZeroU64) -> Option<Coordinator> {
    if &b[..4] != b"ADR1"
        || b[4..12] != epoch.get().to_le_bytes()
        || checksum(&b[..PAYLOAD]) != b[PAYLOAD..]
    {
        return None;
    }
    let number = |bytes: &[u8]| NonZeroU64::new(u64::from_le_bytes(bytes.try_into().ok()?));
    let target = Instance {
        pid: NonZeroU32::new(u32::from_le_bytes(b[20..24].try_into().ok()?))?,
        birth: number(&b[24..32])?,
        session: number(&b[32..40])?,
        agent_build: number(&b[40..48])?,
    };
    let sequence = number(&b[12..20])?.get();
    let request = Request {
        epoch,
        id: sequence,
        target,
        module_sha256: b[48..80].try_into().ok()?,
    };
    let agent = match b[PAYLOAD - 1] % 4 {
        0 => AgentState::Unclaimed,
        1 => AgentState::Running,
        n => AgentState::Finished(Reply {
            request,
            sender: target,
            outcome: if n == 2 {
                Outcome::Applied
            } else {
                Outcome::Rejected
            },
        }),
    };
    let state = match (b[PAYLOAD - 1], agent) {
        (0..=3, _) => State::InFlight(request),
        (4..=7, _) => State::Unknown(request),
        (10 | 11, AgentState::Finished(reply)) => State::Confirmed(reply),
        (12, _) => State::Cancelled(request),
        _ => return None,
    };
    Some(Coordinator {
        epoch,
        sequence,
        state,
        agent,
    })
}
