//! Offline event model for a single selected module. No transport or host calls.
//! One trusted coordinator serializes all events and survives panel/agent changes.
//! Its epoch must never be reused. Identity and timer events are trusted.
//! The optional file-backed experiment serializes cooperating local workers.

#[path = "request_store.rs"]
pub mod store;

use std::num::{NonZeroU32, NonZeroU64};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Instance {
    pub pid: NonZeroU32,
    pub birth: NonZeroU64,
    pub session: NonZeroU64,
    pub agent_build: NonZeroU64,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Request {
    pub epoch: NonZeroU64,
    pub id: u64,
    pub target: Instance,
    pub module_sha256: [u8; 32],
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Outcome {
    Applied,
    Rejected,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Reply {
    pub request: Request,
    pub sender: Instance,
    pub outcome: Outcome,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum State {
    Idle,
    InFlight(Request),
    Unknown(Request),
    Confirmed(Reply),
    Cancelled(Request),
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum AgentState {
    Unclaimed,
    Running,
    Finished(Reply),
}

pub struct Coordinator {
    epoch: NonZeroU64,
    sequence: u64,
    state: State,
    agent: AgentState,
}

impl Coordinator {
    pub fn new(epoch: NonZeroU64) -> Self {
        Self {
            epoch,
            sequence: 0,
            state: State::Idle,
            agent: AgentState::Unclaimed,
        }
    }

    pub fn state(&self) -> State {
        self.state
    }

    pub fn submit(&mut self, target: Instance, module_sha256: [u8; 32]) -> Option<Request> {
        if !matches!(
            self.state,
            State::Idle | State::Confirmed(_) | State::Cancelled(_)
        ) {
            return None;
        }
        self.sequence = self.sequence.checked_add(1)?;
        let request = Request {
            epoch: self.epoch,
            id: self.sequence,
            target,
            module_sha256,
        };
        self.state = State::InFlight(request);
        self.agent = AgentState::Unclaimed;
        Some(request)
    }

    // Only a successful claim represents permission to begin the simulated action.
    pub fn claim(&mut self, receiver: Instance, local_sha256: [u8; 32], request: Request) -> bool {
        if self.state != State::InFlight(request)
            || self.agent != AgentState::Unclaimed
            || request.target != receiver
            || request.module_sha256 != local_sha256
        {
            return false;
        }
        self.agent = AgentState::Running;
        true
    }

    // A timeout cannot cancel an action that already started.
    pub fn finish(
        &mut self,
        sender: Instance,
        request: Request,
        outcome: Outcome,
    ) -> Option<Reply> {
        if !matches!(self.state, State::InFlight(r) | State::Unknown(r) if r == request)
            || self.agent != AgentState::Running
            || request.target != sender
        {
            return None;
        }
        let reply = Reply {
            request,
            sender,
            outcome,
        };
        self.agent = AgentState::Finished(reply);
        Some(reply)
    }

    pub fn accept(&mut self, reply: Reply) -> bool {
        if self.state != State::InFlight(reply.request) || self.agent != AgentState::Finished(reply)
        {
            return false;
        }
        self.state = State::Confirmed(reply);
        true
    }

    // A timer or disconnect event refers to exactly one operation.
    pub fn timeout(&mut self, request: Request) {
        if self.state == State::InFlight(request) {
            self.state = State::Unknown(request);
        }
    }

    // A timeout alone never authorizes a retry. Under the same lock as claim,
    // fence the original ticket only if no worker has ever acquired it.
    pub fn cancel_unclaimed(&mut self, request: Request) -> bool {
        if self.state != State::Unknown(request) || self.agent != AgentState::Unclaimed {
            return false;
        }
        self.state = State::Cancelled(request);
        true
    }

    // An explicit status check reads the original agent record, never a late reply.
    // Without that evidence the model remains blocked, even across target changes.
    pub fn reconcile(&mut self, original: Instance, request: Request) -> bool {
        let AgentState::Finished(reply) = self.agent else {
            return false;
        };
        if self.state != State::Unknown(request)
            || reply.request != request
            || reply.sender != original
        {
            return false;
        }
        self.state = State::Confirmed(reply);
        true
    }
}
