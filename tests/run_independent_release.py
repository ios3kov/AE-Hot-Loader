"""Owned native/pipe controls only. No AE, debugger or installation."""
import hashlib
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]).resolve()
OUT.mkdir(parents=True, exist_ok=False)
results = []


def run(args):
    completed = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=60)
    results.append(dict(argv=args, code=completed.returncode, stdout=completed.stdout, stderr=completed.stderr))
    if completed.returncode:
        raise RuntimeError('owned validation failed')
    return completed.stdout


def inherited(binary, mode):
    read_fd, write_fd = os.pipe()
    child = None
    try:
        child = subprocess.Popen([str(binary), '--inherited', str(read_fd)],
                                 pass_fds=(read_fd,), cwd=ROOT,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        os.close(read_fd)
        read_fd = -1
        frame = bytearray()
        deadline = time.monotonic() + 1
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout, selectors.EVENT_READ)
            while not frame.endswith(b'\nEND\n'):
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    raise RuntimeError('owned child READY timeout')
                data = os.read(child.stdout.fileno(), 1)
                if not data or len(frame) >= 1024:
                    raise RuntimeError('invalid bounded owned READY')
                frame.extend(data)
        # Ground truth is cooperative fixture data, not an AE activation receipt.
        if mode == 'valid':
            message = bytes(frame)
        elif mode == 'wrong_nonce':
            message = bytes(frame).replace(b'nonce=a', b'nonce=b', 1)
        elif mode == 'duplicate':
            message = bytes(frame) * 2
        elif mode == 'absent':
            message = b''
        else:
            raise ValueError(mode)
        if message:
            if os.write(write_fd, message) != len(message):
                raise RuntimeError('partial owned RELEASE write')
        os.close(write_fd)
        write_fd = -1  # EOF terminates this one-shot stream.
        stdout, stderr = child.communicate(timeout=3)
        expected = b'CALLS=1\n' if mode == 'valid' else b'CALLS=0\n'
        if child.returncode != 0 or stdout != expected or stderr:
            raise RuntimeError('owned inherited-pipe call-count mismatch')
        results.append(dict(mode=mode, scope='OWNED_INHERITED_PIPE', code=child.returncode,
                            call_count=int(mode == 'valid')))
    finally:
        for fd in (read_fd, write_fd):
            if fd >= 0:
                os.close(fd)
        if child is not None and child.poll() is None:
            child.kill()  # Only the direct disposable fixture child created above.
            child.communicate(timeout=3)


try:
    common = ['xcrun', 'clang++', '-std=c++17', '-arch', 'arm64', '-O0', '-g',
              '-Wall', '-Wextra', '-Werror', '-fno-omit-frame-pointer']
    for label, flags in [('native', []), ('sanitized', ['-fsanitize=address,undefined'])]:
        for source in ('terminal_reader_gate', 'independent_release'):
            binary = OUT / (source + '-' + label)
            run(common + flags + [str(ROOT / 'tests' / (source + '.cpp')), '-o', str(binary)])
            output = run([str(binary)])
            if source == 'independent_release' and output.strip() != 'PASS_INDEPENDENT_RELEASE_19_PATHS':
                raise RuntimeError('missing native RELEASE receipt')
    for mode in ('valid', 'wrong_nonce', 'duplicate', 'absent'):
        inherited(OUT / 'independent_release-native', mode)
    paths = [ROOT / 'experiments/startup_calibration' / name for name in
             ('TerminalReaderGate.hpp', 'IndependentRelease.hpp')]
    paths += [ROOT / 'tests' / name for name in
              ('terminal_reader_gate.cpp', 'independent_release.cpp', 'run_independent_release.py')]
    manifest = dict(status='PASS_OWNED_RELEASE_ONLY', parent_head=run(['git', 'rev-parse', 'HEAD']).strip(),
                    results=results, hashes={str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                                           for p in paths + list(OUT.glob('*-native')) + list(OUT.glob('*-sanitized'))})
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('PASS: 12 gate modes, 19 RELEASE paths, ASan/UBSan, 4 inherited-pipe episodes')
except BaseException:
    (OUT / 'failure.json').write_text(json.dumps(results, indent=2) + '\n')
    raise
