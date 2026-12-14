"""One owned test-project palette. No host operations at import time."""
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import time

INPUT_SHA = '064159cd0df13d32657d3682f5b4cd15cb0d8f3edeea6ab9be3df8748f2b483d'
MAX_CATALOG = 96 * 1024
MAX_SEQ = 32


def need(ok, reason):
    if not ok:
        raise ValueError('Project panel: ' + reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def catalog(candidates):
    need(isinstance(candidates, dict) and len(candidates) <= 32 and
         all(isinstance(p, Path) for p in candidates) and len({p.parent for p in candidates}) <= 1, 'catalog scope')
    rows = []
    for source in sorted(candidates):
        guest = candidates[source]
        path = str(source)
        need(source.is_absolute() and source.suffix == '.plugin' and source.parent != Path('/')
             and not any(x in path for x in ('/.', '//', '%', '\\')), 'invalid path')
        fields = []
        for value, limit in ((guest.get('name'), 128), (guest.get('version'), 64), (guest.get('match'), 127),
                             (path, 1024)):
            need(isinstance(value, str) and 0 < len(value) <= limit and value.isascii() and value.isprintable(),
                 'unsafe metadata')
            fields.append(value.encode('ascii').hex())
        pin = guest.get('sha256')
        need(isinstance(pin, str) and re.fullmatch('[0-9a-f]{64}', pin), 'invalid SHA-256')
        rows.append('|'.join(fields + [pin]))
    data = ('\n'.join(rows) + '\n').encode('ascii')
    need(len(data) <= MAX_CATALOG, 'oversized catalog')
    return data


def ack(request, event, payload):
    need(isinstance(request, bytes) and re.fullmatch(
        rb'AEHL-CAL-REQUEST-2 [0-9a-f]{32} [1-9][0-9]{0,9} [1-9][0-9]{0,19} [1-9][0-9]{0,18} '
        rb'OWNED-GENERIC-PROJECT [0-9a-f]{64} [0-9a-f]{64}\n', request), 'invalid session request')
    prefix = request[:-1].replace(b' OWNED-GENERIC-PROJECT ', b' OWNED-GENERIC-ACK ')
    return prefix + f' {digest(event)} {digest(payload)}\n'.encode('ascii')


def number(value):
    need(re.fullmatch(r'0|[1-9][0-9]{0,15}', value) and int(value) < 2**53, 'invalid number')
    return int(value)


class Session:
    def __init__(self):
        self.seq = self.generation = self.revision = 0
        self.source = self.index = self.comp = self.layer = None
        self.candidates = {}
        self.closed = False

    def accept(self, event, candidates):
        need(not self.closed and self.seq < MAX_SEQ, 'closed session')
        self.closed = True  # Every error is terminal.
        need(isinstance(event, bytes) and 0 < len(event) <= 256 and event.endswith(b'\n')
             and event.count(b'\n') == 1, 'invalid event')
        values = event[:-1].decode('ascii').split('|')
        action = values[0]
        need(len(values) == {'RELOAD': 4, 'CONNECT': 6, 'APPLY': 8}.get(action), 'unexpected command')
        seq, generation, revision = map(number, values[1:4])
        need(seq == self.seq + 1 and generation == self.generation and revision > 0
             and self.revision in (0, revision), 'stale event')
        if action == 'RELOAD':
            need(self.source is None, 'reload after connect')
            catalog(candidates)
            self.candidates = deepcopy(candidates)
            self.generation = seq
        else:
            index = number(values[4])
            need(self.candidates == candidates and index < len(candidates), 'stale catalog')
            source = sorted(candidates)[index]
            need(values[5] == candidates[source]['sha256'], 'different binary')
            if action == 'CONNECT':
                need(self.source is None, 'already connected')
                self.index, self.source = index, source
            else:
                need(self.source == source and self.index == index, 'different selection')
                self.comp, self.layer = map(number, values[6:])
                need(0 < self.comp < 2**31 and 0 < self.layer < 2**31, 'invalid target')
        self.seq, self.revision = seq, revision
        self.closed = action == 'APPLY'
        return action



def project_data(ops, source):
    data = ops.read(source, 8 * 1024 * 1024)
    need(digest(data) == INPUT_SHA, 'нужна исходная копия Input.aep из проверки шага 5')
    return data


def evidence(api, record, control, observed, session):
    live, reference = api.live, api.reference
    read = lambda leaf: api.ops.read(control / leaf, 4096)
    result = live.fields(read('result'), 'AEHL-CAL-RESULT-2')
    key = result.get('key')
    build = record['build_id']
    need(result == dict(build=build, status='LISTED_APPLIED', stage='generic-project', key=key,
                        cleanup='PASS', cleanup_safe='NO', render='NOT_RUN'), api.generic_failure(record, control, result))
    names = live.verify_names(record, result, [read('names-' + str(i)) for i in range(3)])
    need(key == str(names['installed_key']), 'unexpected slot key')
    owner = dict(build=build, pid=str(observed['pid']), birth=str(live.birth(observed)), key=key)
    applied = live.fields(read('panel-applied'), 'AEHL-PANEL-APPLIED-1')
    after = applied.get('revision_after', '')
    need(session.comp == 1 and session.layer in (15, 17) and number(after) > session.revision
         and applied == dict(owner, comp_id=str(session.comp), layer_id=str(session.layer), seq=str(session.seq),
                             revision_before=str(session.revision), revision_after=after,
                             sha256=record['generic_guest']['sha256'], project_sha256=INPUT_SHA), 'unconfirmed apply')
    slot = live.fields(read('generic-slot'), 'AEHL-GENERIC-SLOT-1')
    binding = slot.get('binding')
    need(binding in ('RESIDENT', 'LOADED') and slot == dict(owner, binding=binding,
         sha256=record['config']['calibration_marker_sha256']), 'unexpected slot module')
    startup, callback = reference._project_startup(record, read('marker-startup'), binding == 'LOADED')
    registry = reference.verify_generic_registry(record, names, observed, read, session.index)
    return dict(applied=applied, registry=registry, slot=slot, startup=startup, callback=callback,
                guest=record['generic_guest'], source=record['generic_source'], process=observed)


def run(api, report, folder, source):
    ops, live = api.ops, api.live
    record = api.manifest()
    need(record.get('generic_project') is True and not record['generic_auto'], 'explicit panel mode required')
    kit = api.generic_package()
    control = ops.OUT / 'control'
    ops.private_directory(control, empty=True)
    path = control / 'Project.aep'
    live.write(path, project_data(ops, source))
    original = ops.fingerprint(path)
    child, observed, check_host, wait_for = api.launch_host(record, control)
    deadline, stop = int(time.time()) + 590, time.monotonic() + 590
    request = live.request(record, observed, deadline, queue_mode=True).replace(
        b' OWNED-STARTUP-QUEUE-CONTROL ', b' OWNED-GENERIC-PROJECT ')[:-1] + b' ' + INPUT_SHA.encode() + b'\n'
    session, receipts = Session(), {}
    bound = baseline = None

    def verify():
        need(api.manifest() == record and ops.fingerprint(path) == original
             and project_data(ops, path) == project_data(ops, source), 'project or manifest changed')
        for name, data in receipts.items():
            need(ops.read(control / name, len(data)) == data, 'changed receipt ' + name)
        if bound is not None:
            need(kit.verify(bound, ops.OUT, installed=True) == baseline, 'installed guest changed')

    def guard():
        check_host()
        need(time.time() < deadline and time.monotonic() < stop and not os.path.lexists(control / 'result'),
             'session expired or ended')

    def publish(leaf, data):
        verify()
        ops.installed()
        guard()
        live.publish(control, data, leaf)
        receipts[leaf] = data

    ops.record('intent.json', dict(build=record['build_id'], process=observed, deadline=deadline,
                                   request_sha256=digest(request), project_sha256=INPUT_SHA, folder=str(folder)))
    publish('request', request)
    while not session.closed:
        seq = session.seq + 1
        leaf = f'panel-event-{seq}'
        wait_for(leaf, stop)
        guard()
        event = receipts[leaf] = ops.read(control / leaf, 256)
        candidates = (session.candidates if bound is not None else
                      api.runtime_catalog(record, folder, guard, allow_empty=True))
        action = session.accept(event, candidates)
        if action == 'RELOAD':
            payload = catalog(candidates)
            publish(f'panel-catalog-{seq}', payload)
        elif action == 'CONNECT':
            selection = kit.bind_runtime(record, ops.OUT, session.source)
            need(selection['generic_guest'] == candidates[session.source], 'changed selection')
            api.inspect_runtime(selection, kit)
            verify()
            ops.installed()
            guard()
            baseline = kit.install(selection, ops.OUT, ops.rename_exclusive)
            bound = selection
            api.verify_pair(ops.MEDIA / ops.BUNDLE, installed=True, bound=bound)
            payload = kit.descriptor(bound, observed, deadline)
            publish('generic-candidate', payload)
        else:
            need(bound and session.comp == 1 and session.layer in (15, 17), 'foreign layer')
            payload = request
        publish(f'panel-ack-{seq}', ack(request, event, payload))
    wait_for('result', stop)
    need(time.monotonic() < stop and time.time() < deadline, 'late apply')
    verify()
    checked = evidence(api, bound, control, observed, session)
    panel_files = {name for name in receipts if name.startswith('panel-')} | {'panel-applied'}
    need({p.name for p in control.glob('panel-*')} == panel_files, 'unexpected panel evidence')
    checked.update(receipts={name: digest(data) for name, data in receipts.items()}, inventory=baseline)
    check_host()
    ops.installed()
    live.write(control / 'checked.json', json.dumps(checked, indent=2).encode())
    pin = ops.fingerprint(control)
    print('Эффект применён. Рендер не проверяли. PID', child.pid, flush=True)
    print('Проверьте, что открыт только тестовый Project.aep. Штатно выйдите из AE.', flush=True)
    print('Для сохранения выберите Save As и новый файл вне control. Не перезаписывайте Project.aep.', flush=True)
    report['exit_code'] = child.wait()
    ops.check_absent()
    ops.installed()
    verify()
    need(report['exit_code'] == 0 and ops.fingerprint(control) == pin, 'changed receipt or abnormal exit')
    report.update(panel=checked, application='APPLY_ONLY', render='NOT_RUN', selection='MANUAL',
                  registration_scope='BRIDGE_ONLY', registration='PASS', absence=True)
