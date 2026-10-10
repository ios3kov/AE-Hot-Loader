"""Bounded owned-fixture call/entry/continuation pairing; no LLDB dependency."""


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


class Pairing:
    def __init__(self, mode):
        need(mode in ('normal', 'reentry', 'unwind'), 'mode')
        self.mode = mode
        self.stack = []
        self.pending = None
        self.seen = []
        self.completed = []
        self.unwound = []
        self.thread = None

    def feed(self, role, thread, values):
        need(self.thread is None or thread == self.thread, 'thread changed')
        self.thread = thread
        if role == 'call':
            need(self.pending is None and len(self.stack) < 2, 'pending/depth')
            id_, parent, depth, mode, sp = values
            expected_id = 2 if self.stack else (1 if not self.seen else 3)
            expected_mode = (3 if self.mode == 'unwind' else 0) if self.stack else (
                {'normal': 0, 'reentry': 1, 'unwind': 2}[self.mode] if id_ == 1 else 0)
            need((id_, parent, depth, mode) == (expected_id,
                 self.stack[-1][0] if self.stack else 0, len(self.stack) + 1, expected_mode), 'call identity')
            need(id_ not in self.seen and sp > 0, 'replay/stack')
            self.pending = (id_, parent, depth, mode, sp)
            return 'entry'
        if role == 'entry':
            need(self.pending is not None and tuple(values) == self.pending, 'call→entry mismatch')
            self.stack.append(self.pending)
            self.seen.append(self.pending[0])
            self.pending = None
            return 'catch' if self.mode == 'unwind' and len(self.stack) == 2 else 'return'
        if role == 'return':
            need(self.pending is None and self.stack and values == (self.stack[-1][4],), 'wrong continuation generation')
            need(not (self.mode == 'unwind' and len(self.stack) == 2), 'unwind misclassified normal')
            self.completed.append(self.stack.pop()[0])
            return 'return'
        if role == 'catch':
            need(self.mode == 'unwind' and self.pending is None and len(self.stack) == 2 and
                 values == (1,), 'unexpected catch')
            self.unwound = [item[0] for item in reversed(self.stack)]
            self.stack.clear()
            return 'return'
        raise ValueError('unknown role')

    def complete(self):
        ids = [1, 3] if self.mode == 'normal' else [1, 2, 3]
        completed = [1, 3] if self.mode == 'normal' else [2, 1, 3] if self.mode == 'reentry' else [3]
        need(self.pending is None and not self.stack and self.seen == ids and
             self.completed == completed and self.unwound == ([2, 1] if self.mode == 'unwind' else []), 'incomplete pairing')
