"""Two distinct calls with pinned outer return; outcome unknown until return."""
from experiments.ordinary_discovery.retarget_protocol import need


class PinnedPairing:
    def __init__(self):
        self.thread = None
        self.phase = 'call'
        self.outer = self.child = None
        self.child_pending = False
        self.discontinuity = False
        self.outer_outcome = None
        self.roles = []

    def feed(self, role, thread, values):
        need(self.thread is None or thread == self.thread, 'thread changed')
        self.thread = thread
        need(role == self.phase or (self.phase == 'child_return' and role == 'return'), 'unexpected boundary')
        if role == 'call':
            need(values[:4] == (1,0,1,0) and values[4] > 0, 'outer call identity')
            self.outer = values; self.phase = 'entry'
        elif role == 'entry':
            need(values == self.outer, 'outer call→entry mismatch')
            self.phase = 'child_call'
        elif role == 'child_call':
            need(values[:4] == (2,1,2,0) and 0 < values[4] < self.outer[4], 'child call identity')
            self.child = values; self.phase = 'child_entry'
        elif role == 'child_entry':
            need(values == self.child, 'child call→entry mismatch')
            self.child_pending = True; self.phase = 'child_return'
        elif role == 'child_return':
            need(self.child_pending and values == (2,0,self.child[4]), 'wrong child continuation')
            self.child_pending = False; self.phase = 'return'
        elif role == 'return':
            need(values[0] == 1 and values[2] == self.outer[4] and values[1] in (0,1), 'wrong outer continuation')
            self.discontinuity = self.child_pending
            need(self.discontinuity or values[1] == 0, 'contradictory outer outcome')
            self.outer_outcome = values[1]; self.phase = 'done'
        self.roles.append(role)
        return self.phase

    def complete(self):
        need(self.phase == 'done', 'outer completion missing')
        return dict(outer_outcome=self.outer_outcome, child_pending=self.child_pending,
                    discontinuity=self.discontinuity,
                    child_exit='UNKNOWN_PENDING_RECEIPTS' if self.child_pending else 'NORMAL_RETURN_OBSERVED')


def reconcile(pairing, text):
    import json
    outcome = pairing['outer_outcome']
    need(outcome in (0,1), 'outcome unavailable')
    rows = [json.loads(line) for line in text.splitlines()]
    prefix = [('ENTER',1,0,1,0), ('WORKER_PROGRESS',1,0,1,0),
              ('ENTER',2,1,2,0), ('WORKER_PROGRESS',2,1,2,0), ('CHOICE',2,1,2,outcome)]
    middle = [('NORMAL_RETURN',2,1,2,0), ('CLEANUP',2,1,2,0), ('CHILD_RETURNED',1,0,1,0)] if outcome == 0 else [
        ('BEFORE_THROW',2,1,2,0), ('CLEANUP',2,1,2,0), ('CHILD_CAUGHT',1,0,1,1)]
    suffix = [('OUTER_NORMAL',1,0,1,outcome), ('CLEANUP',1,0,1,0), ('DRIVER_RESULT',1,0,1,outcome)]
    need(len(rows) <= 48 and [(r['kind'],r['id'],r['parent'],r['depth'],r['outcome']) for r in rows]
         == prefix+middle+suffix, 'cleanup/catch/worker receipts contradict')
    need(pairing['child_pending'] == pairing['discontinuity'] == (outcome == 1), 'pending/outcome inconsistent')
    return dict(status='PASS_FIXTURE_DISTINCT_SITE_PAIRING', outcome=outcome,
                child_exit='CHILD_UNWIND_CAUGHT_BY_OUTER' if outcome else 'NORMAL_RETURN_OBSERVED',
                retired_child=dict(id=2,exit='UNWOUND' if outcome else 'NORMAL'),
                outer_completion=dict(id=1,exit='NORMAL',outcome=outcome), events=rows)
