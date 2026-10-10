"""Same-controller native channel binding; no guessed Mach ABI in Python."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import threading

from experiments.startup_trace.image import need
from experiments.startup_trace.lldb_collector import write_once


def enabled_sites(state):
    need(set(state) == {'bvr', 'bcr', 'mdscr_el1'} and
         len(state['bvr']) == len(state['bcr']) == 16 and
         all(type(v) is int and 0 <= v < 2**64 for v in
             (*state['bvr'], *state['bcr'], state['mdscr_el1'])), 'debug state format')
    return {address for address, control in zip(state['bvr'], state['bcr']) if control & 1}


def interpret_readback(receipt, expected, tids):
    if receipt.get('status') != 'TRANSFERRED_STATE_CAPTURED':
        return dict(status='READBACK_UNAVAILABLE', physical_coverage='UNKNOWN')
    need(receipt['cleanup'] is True and receipt['census_return'] == 0 and
         receipt['census_count'] == len(receipt['threads']) and 0 < len(tids) <= 64, 'readback census')
    actual = set()
    missing = []
    for row in receipt['threads']:
        need(row['id_return'] == row['state_return'] == 0 and row['id_count'] == 6 and
             row['state_count'] == 130 and type(row['thread_id']) is int, 'readback ABI/count')
        need(row['thread_id'] not in actual, 'duplicate readback thread')
        actual.add(row['thread_id'])
        absent = set(expected.values()) - enabled_sites(row['state'])
        if absent: missing.append(dict(thread_id=row['thread_id'], absent=sorted(absent)))
    templ = receipt['template']
    need(templ['return'] == 0 and templ['count'] == 130, 'template ABI/count')
    template_missing = sorted(set(expected.values()) - enabled_sites(templ['state']))
    return dict(status='CAPTURED_EXPECTED_SITES' if actual == set(tids) and not missing and not template_missing
                else 'CAPTURED_WITH_COVERAGE_GAPS', census_matches=actual == set(tids),
                thread_missing=missing, template_missing=template_missing,
                closed_thread_set='UNKNOWN', later_inheritance='UNKNOWN', software_fallback='UNKNOWN')


class Channel:
    def __init__(self, config, binary, output):
        self.output = Path(output); self.owner = threading.get_ident(); self.sequence = 0
        self.accepted = False; self.delivered = False; self.closed = False
        path = Path(config['library']['path'])
        need(not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest() == config['library']['sha256'], 'channel library differs')
        self.library = ctypes.CDLL(str(path))
        signatures = {'init': [ctypes.c_char_p]*3, 'bind': [ctypes.c_int],
                      'restore': [], 'receive': [], 'read': [], 'close': [], 'topology': [ctypes.c_int, ctypes.c_char_p]}
        for name, args in signatures.items():
            function = getattr(self.library, 'aehl_channel_' + name)
            function.argtypes = args; function.restype = ctypes.c_char_p
        self.config = config
        try:
            receipt = self.call('init', config['mode'].encode(), config['nonce'].encode(), str(binary).encode())
            need(receipt['controller_pid'] == os.getpid() and receipt['status'] == 'CHANNEL_READY', 'channel initialization refused')
            self.slot = receipt['slot']; need(type(self.slot) is int and 0 <= self.slot < 3, 'registered slot')
        except Exception:
            self.close()
            raise

    def call(self, name, *args):
        need(threading.get_ident() == self.owner and not self.closed, 'channel owner/lifecycle')
        self.sequence += 1
        write_once(self.output/('channel-operation-%02d-begin.json' % self.sequence), dict(operation=name))
        raw = getattr(self.library, 'aehl_channel_' + name)(*args)
        need(raw and len(raw) <= 65536, 'channel output bounds')
        receipt = json.loads(raw)
        write_once(self.output/('channel-operation-%02d-return.json' % self.sequence), dict(operation=name, result=receipt))
        return receipt

    def launch_stop(self, process, lldb):
        need(process.GetState() == lldb.eStateStopped, 'not launch stop')
        receipt = dict(stop_id=process.GetStopID(), unique_id=process.GetUniqueID(),
                       bind=self.call('bind', int(process.GetProcessID())), restore=self.call('restore'))
        need(receipt['restore']['status'] == 'REGISTRATION_RESTORED', 'controller registration not restored')
        receipt['queue'] = self.call('receive')
        need(receipt['queue']['status'] == 'QUEUE_EMPTY', 'capability present before natural initialization')
        write_once(self.output/'channel-launch-stop.json', receipt)

    def checkpoint(self, process, target, breaks, lldb, label):
        guard = (process.GetUniqueID(), process.GetStopID())
        need(process.GetState() == lldb.eStateStopped, 'channel read requires public stop')
        receipt = dict(label=label, stop_id=guard[1], unique_id=guard[0])
        if not self.delivered:
            receipt['receive'] = self.call('receive')
            self.accepted = receipt['receive']['status'] == 'CAPABILITY_ACCEPTED'
            self.delivered = receipt['receive']['status'] == 'CHANNEL_RIGHT_ACCEPTED'
        receipt['accepted'] = self.accepted
        receipt['channel_delivered'] = self.delivered
        receipt['task_read_transferred'] = False
        if self.accepted:
            expected = {role: bp.GetLocationAtIndex(0).GetLoadAddress() for role,bp in breaks.items()}
            before = sorted(t.GetThreadID() for t in process)
            receipt['readback'] = self.call('read')
            after = sorted(t.GetThreadID() for t in process)
            receipt['expected'] = expected; receipt['sb_threads_before'] = before; receipt['sb_threads_after'] = after
            receipt['interpretation'] = interpret_readback(receipt['readback'], expected, before)
            need(before == after, 'SB thread census changed')
        need(process.GetState() == lldb.eStateStopped and
             (process.GetUniqueID(), process.GetStopID()) == guard, 'channel checkpoint changed')
        write_once(self.output/('channel-checkpoint-' + label + '.json'), receipt)
        return receipt

    def close(self):
        if self.closed: return None
        receipt = self.call('close')
        self.closed = receipt.get('status') == 'CHANNEL_CLOSED' and receipt.get('cleanup') is True
        return receipt
