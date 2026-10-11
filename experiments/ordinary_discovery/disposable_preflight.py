"""Offline admission check. Never imports LLDB, launches or signals a process.

Hash agreement is artifact applicability only. This tool cannot grant authority
or certify backend service effects by changing a JSON status.
"""
import hashlib
import json
from pathlib import Path


REQUIRED = frozenset({
    'async_attach_initial_stop', 'loader_runtime_stop_services',
    'backend_memory_and_unwind', 'internal_breakpoints_and_resume',
    'selected_site_install_restore', 'signal_and_unexpected_stop',
    'normal_quit_exit', 'failure_identity_bound_disposition',
})


def evaluate(root):
    root = Path(root)
    envelope = json.loads((root / 'docs/research/disposable_service_envelope.json').read_text())
    approval = json.loads((root / 'docs/research/disposable_session_proposal.json').read_text())
    issues = []
    if approval.get('approval_received') is not True:
        issues.append('disposition approval absent')
    authority = approval.get('authorization', {})
    count = authority.get('AE_episodes_started')
    if type(count) is not int or count != 0 or authority.get('consumed') is not False:
        issues.append('one-episode authorization unavailable or already consumed')
    pins = envelope.get('file_pins', [])
    if not pins:
        issues.append('artifact pins absent')
    for pin in pins:
        path = Path(pin['path'])
        if not path.is_absolute():
            path = root / path
        try:
            digest = hashlib.sha256()
            with path.open('rb') as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(block)
            actual = digest.hexdigest()
        except OSError:
            issues.append('pin unavailable: ' + pin['role'])
        else:
            if actual != pin['sha256']:
                issues.append('pin mismatch: ' + pin['role'])
    rows = envelope.get('operations', [])
    ids = [row.get('id') for row in rows]
    if len(ids) != len(set(ids)) or set(ids) != REQUIRED:
        issues.append('mandatory service inventory missing, duplicated or changed')
    for row in rows:
        if row.get('status') != 'CLOSED_INSTALLED_PROFILE':
            issues.append('service unresolved: ' + str(row.get('id')))
    # Finite decision: the present implementation is deliberately offline-only.
    # Even forged CLOSED labels never expose an executable launcher.
    issues.append('live disposable launcher/controller not implemented or reviewed')
    return {'status': 'STOP_BEFORE_AE_LAUNCH', 'AE_allowed': False,
            'runtime_allowed': False, 'approval_consumed': False,
            'blockers': issues, 'scope': 'offline applicability and inventory only'}


def main():
    root = Path(__file__).resolve().parents[2]
    print(json.dumps(evaluate(root), indent=2))
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
