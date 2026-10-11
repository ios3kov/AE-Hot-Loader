"""Parent-owned one-shot pipe transport; no launcher or execution authority.

Future direct-child launch must use close_fds=True and exactly pass_fds below.
Never include these fds when launching debugger/helpers. The child original read
end is session-scoped; callback cleanup closes only the child's duplicate.
"""
import fcntl
import os
import stat


class ParentReleaseChannel:
    def __init__(self):
        self.read_fd, self.write_fd = os.pipe()
        self.used = False
        self.child_started = False
        try:
            if min(self.read_fd, self.write_fd) < 3:
                raise ValueError('reserved standard descriptor')
            for fd in (self.read_fd, self.write_fd):
                os.set_inheritable(fd, False)
            flags = fcntl.fcntl(self.write_fd, fcntl.F_GETFL)
            fcntl.fcntl(self.write_fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)
            self.atomic_limit = min(1024, os.fpathconf(self.write_fd, 'PC_PIPE_BUF'))
            if not stat.S_ISFIFO(os.fstat(self.read_fd).st_mode):
                raise ValueError('not a pipe')
        except BaseException:
            self.close()
            raise

    @property
    def pass_fds(self):
        if self.child_started or self.read_fd is None or self.used:
            raise ValueError('child inheritance already consumed or channel closed')
        return (self.read_fd,)

    def child_launched(self):
        if self.child_started or self.read_fd is None or self.used:
            raise ValueError('child launch acknowledgement invalid')
        self.child_started = True
        self._close('read_fd')

    def send_once(self, frame):
        """One nonblocking atomic write then EOF; never a Continue operation.

        Caller must separately validate producer binding, deadline, installation
        and authority. Failure consumes the channel; no retry or renewed frame.
        A successful write says nothing about child consumption or execution.
        """
        if self.used:
            raise ValueError('RELEASE already consumed')
        self.used = True
        try:
            if not self.child_started or self.write_fd is None:
                raise ValueError('no direct child inheritance acknowledgement')
            if not isinstance(frame, bytes) or not 0 < len(frame) <= self.atomic_limit:
                raise ValueError('RELEASE frame extent')
            if os.write(self.write_fd, frame) != len(frame):
                raise ValueError('RELEASE write outcome unknown')
        finally:
            self._close('write_fd')

    def _close(self, name):
        fd = getattr(self, name)
        setattr(self, name, None)
        if fd is not None:
            os.close(fd)  # Do not retry close after uncertain EINTR/failure.

    def close(self):
        self.used = True
        try:
            self._close('write_fd')  # Refusal sends EOF without RELEASE.
        finally:
            self._close('read_fd')

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
