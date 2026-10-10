"""The normal launcher must refuse a terminal profile before any host operation."""
import hashlib,importlib.util,json,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('terminal_normal_runner',ROOT/'experiments/startup_calibration/run.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
class PreparationTests(unittest.TestCase):
    def test_terminal_profiles_refused_before_host_fields(self):
        for value in [True,1,'true',None]:
            with self.subTest(value=value),tempfile.TemporaryDirectory() as td:
                p=Path(td).resolve()/'manifest.json';raw=json.dumps({'terminal_reader':value}).encode();p.write_bytes(raw)
                with self.assertRaisesRegex(Exception,'terminal reader requires a separately admitted observer'):
                    runner.prepare(p,hashlib.sha256(raw).hexdigest())
if __name__=='__main__':unittest.main()
