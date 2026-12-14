import hashlib
import importlib.util
from pathlib import Path
import subprocess
import tempfile

BUILD = 'a' * 40 + ':' + 'b' * 32
TOKEN = 'c' * 32
OWNER = {'pid': 73, 'start': '55.000221'}
DEADLINE = 1200000000
FLAGS, FLAGS2 = 0x02000440, 0x08800000
HERE = Path(__file__).parent


def hexstr(value):
    return str(value).encode('utf-8').hex()


def canonical(source):
    entries = {
        'Contents/Info.plist': '1' * 64,
        'Contents/MacOS/Resume': 'e' * 64,
        'Contents/Resources/Resume.rsrc': '3' * 64,
        'Contents/_CodeSignature/CodeResources': '4' * 64,
    }
    raw = ['AEHL-GENERIC-SELECTION-1', BUILD, TOKEN, '73', '55000221',
           str(DEADLINE), hexstr(source), hexstr(source.name), 'EffectMain',
           'e' * 64, 'd' * 32, hexstr('7.1'), hexstr('AEHL.Test'), hexstr('Test Resume'),
           str(FLAGS), str(FLAGS2), '32769', str(len(entries))]
    raw.extend(f'{hexstr(name)}:{sha}' for name, sha in entries.items())
    return raw, entries


def serialize(lines):
    return ('\n'.join(lines) + '\n').encode('ascii')


def descriptor_from_production(path, source, entries):
    spec = importlib.util.spec_from_file_location('runtime_generic', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    bundle = source.parent / 'private' / source.name
    record = {'build_id': BUILD, 'run_id': 'b'*32, 'token': TOKEN, 'generic_runtime': True,
              'generic_flags': FLAGS, 'generic_flags2': FLAGS2, 'match_name': 'AEHL.G.' + 'b'*24,
              'generic_source': str(source), 'generic': 'opacity',
              'generic_guest': dict(entry='EffectMain', sha256='e' * 64, uuid='d' * 32,
                  version='7.1', match='AEHL.Test', name='Test Resume', flags=FLAGS,
                  flags2=FLAGS2, eVER=32769, files=entries, bundle=str(bundle),
                  module=str(bundle/'Contents/MacOS/Resume'))}
    padded = module.descriptor(record, OWNER, DEADLINE)
    assert module.descriptor(record, dict(OWNER, start='55.221'), DEADLINE) == padded
    return padded


def run(basedir, descriptor_module=None):
    root = basedir / 'private'
    root.mkdir()
    source = basedir / 'source directory' / 'Resume.plugin'
    source.mkdir(parents=True)
    fixture = basedir / 'descriptor'
    lines, entries = canonical(source)
    valid = serialize(lines)
    if descriptor_module:
        assert descriptor_from_production(descriptor_module, source, entries) == valid
    def test(data, expect):
        fixture.write_bytes(data)
        args = [str(basedir/'candidate'), str(fixture), str(root), str(source), hashlib.sha256(data).hexdigest()]
        result = subprocess.run(args, capture_output=True, check=False)
        assert result.returncode == expect, (result.returncode, expect, result.stdout, result.stderr)
    test(valid, 0)
    for index, value in [
        (0, 'AEHL-GENERIC-SELECTION-2'), (1, BUILD.upper()), (2, TOKEN.upper()), (3, '74'),
        (4, '55000222'), (5, '1200000001'), (6, hexstr('/tmp/../Resume.plugin')),
        (6, hexstr('/tmp/Résumé.plugin')), (6, hexstr('/tmp/%2f/Resume.plugin')),
        (7, hexstr('Other.plugin')), (8, 'Effect-Main'), (9, 'E' * 64),
        (10, 'd' * 31), (11, '0a'), (12, hexstr('a' * 128)), (13, 'f'),
        (14, str(FLAGS ^ 1)), (15, '0'), (16, '4294967296'), (17, '04'),
        (18, hexstr('Contents/../Info.plist') + ':' + '1' * 64),
        (19, lines[18]), (19, lines[20]),
    ]:
        altered = lines.copy()
        altered[index] = value
        test(serialize(altered), 2)
    for changed in [valid[:-1], valid + b'\n', valid + b'unexpected\n', b'a' * (600 * 1024 + 1)]:
        test(changed, 2)
    print('Descriptor: 1 accepted, 27 rejected before load.')


if __name__ == '__main__':
    import sys
    with tempfile.TemporaryDirectory(prefix='aehl-candidate-') as temp:
        root = Path(temp).resolve()
        bridge = HERE.resolve().parent / 'experiments/marker_bridge'
        subprocess.run(['clang++', '-std=c++17', '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined',
                        '-I' + str(bridge), str(HERE / 'runtime_selection_candidate.cpp'),
                        '-o', str(root / 'candidate')], check=True)
        run(root, Path(sys.argv[1]) if len(sys.argv) > 1 else bridge / 'generic.py')
