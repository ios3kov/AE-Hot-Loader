"""Offline candidate check; emits gates, never launches/attaches/installs AE."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from experiments.ordinary_discovery.prepare_terminal_ancestry import prepare
from experiments.ordinary_discovery.terminal_controller import GATES

def check(manifest_path):
    record=json.loads(Path(manifest_path).read_text())
    if record.get('terminal_reader') is not True:raise ValueError('not a terminal candidate')
    binary=[b for b in record['bundles'] if b['bundle'].startswith('AEHLCalibration')]
    if len(binary)!=1:raise ValueError('observer inventory')
    item=binary[0];leaf=Path(manifest_path).resolve().parent/item['bundle']/'Contents/MacOS'/item['bundle'].removesuffix('.plugin')
    ancestry=prepare(leaf)
    if ancestry['sha256']!=item['binary_sha256']:raise ValueError('candidate binary digest')
    gates={key:False for key in GATES}
    return dict(status='BLOCKED_BEFORE_LAUNCH',basis='OFFLINE_CANDIDATE_CHECK',
        candidate_sha256=ancestry['sha256'],candidate_uuid=ancestry['uuid'],manifest_sha256=hashlib.sha256(Path(manifest_path).read_bytes()).hexdigest(),
        host_binding=record['observer_host_binding'],gate_results=gates,missing=list(GATES),
        prepared=['controller_state_machine','SB_register_frame_adapter','raw_journal_adapters','eight_frame_candidate'],
        launch='NOT_RUN',install='NOT_RUN',AE='NOT_RUN',release=False,
        note='Candidate/file checks do not establish live bindings, process identity, service admission or safe closure.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();result=check(args.manifest)
    with args.output.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(result['status'])
