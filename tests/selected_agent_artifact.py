"""Explicit test of an owned diagnostic bundle. Never invokes the AE entry point."""
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
import ctypes
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MARKER = 'AEHLMarker7666fbbb5bc6'
RUN = '7666fbbb5bc649d4bf87db9f53b8a738'
RESOURCE = 'e24ea0c61846527990b04927c07e3f01aecfb9105e980e50c2e6ab7be030ec52'
BINARY = '81a64827b5c01912dc7ac6abf2f1574c7bcc1b81d854460fbf724d92d66a897b'
RECEIPT = f'LOCAL_SNAPSHOT_READY:{RUN}:4:58913:{BINARY}:{RESOURCE}:NOT_RUN'.encode()


def dylib(kit):
    return kit / 'kit/AEHotLoaderAgent.plugin/Contents/MacOS/AEHotLoaderAgent'


def check_library(test, kit, selected):
    binary = dylib(kit)
    subprocess.run(['/usr/bin/codesign', '--verify', '--strict', str(binary.parents[2])],
                   check=True, timeout=15)
    test.assertEqual(subprocess.check_output(['/usr/bin/lipo', '-archs', str(binary)], text=True).strip(), 'arm64')
    symbols = subprocess.check_output(['/usr/bin/nm', '-a', str(binary)])
    strings = subprocess.check_output(['/usr/bin/strings', '-a', str(binary)])
    test.assertEqual(b'AEHotLoader_AgentSelectedReference' in symbols, selected)
    for unexpected in (b'AEHotLoader_LoadPluginFolder', b'discover_ordinary_plugins', b'InternalLoader.cpp'):
        test.assertNotIn(unexpected, symbols + strings)


@contextmanager
def substituted(kit, mode='tampered'):
    path = kit / 'selected-reference' / (MARKER + '.plugin') / 'Contents/Resources' / (MARKER + '.rsrc')
    original = path.read_bytes()
    assert hashlib.sha256(original).hexdigest() == RESOURCE
    with tempfile.TemporaryDirectory(dir=kit.parent, prefix='aehl-selected-agent-test-') as work:
        saved = Path(work) / 'original'
        path.rename(saved)
        try:
            if mode == 'tampered':
                with path.open('xb') as replacement:
                    replacement.write(original[:-1] + bytes([original[-1] ^ 1]))
            elif mode == 'symlink':
                path.symlink_to(saved)
            yield
        finally:
            path.unlink(missing_ok=True)
            saved.rename(path)


@contextmanager
def replaced_root(kit):
    root = kit / 'selected-reference'
    with tempfile.TemporaryDirectory(dir=kit.parent, prefix='aehl-selected-agent-root-') as work:
        saved = Path(work) / 'original'
        root.rename(saved)
        try:
            shutil.copytree(saved, root)
            assert root.stat().st_ino != saved.stat().st_ino
            yield
        finally:
            if root.exists():
                shutil.rmtree(root)
            saved.rename(root)


def child(kit, scenario):
    library = ctypes.CDLL(str(dylib(kit)))
    getter = library.AEHotLoader_AgentSelectedReference
    getter.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    getter.restype = ctypes.c_int

    def expect(code):
        out = ctypes.create_string_buffer(b'X' * 512)
        assert getter(out, len(out)) == code
        assert out.value == (RECEIPT if code == 0 else b'')

    if scenario == 'valid':
        out = ctypes.create_string_buffer(b'XX', 3)
        with substituted(kit):
            assert getter(None, 32) == -1
            assert getter(out, 0) == -1 and out.raw == b'XX\0'
        assert getter(out, 1) == -2 and out.raw == b'\0X\0'
        expect(0)
        with substituted(kit), ThreadPoolExecutor(max_workers=2) as pool:
            expect(0)
            for check in [pool.submit(expect, 0) for _ in range(4)]:
                check.result()
    elif scenario in ('tampered', 'missing', 'symlink'):
        with substituted(kit, scenario):
            expect(-3)
        expect(-3)
    elif scenario == 'root-replacement':
        with replaced_root(kit):
            expect(-3)
        expect(-3)
    else:
        raise ValueError('unknown test scenario')


class SelectedAgentArtifactTests(unittest.TestCase):
    def test_build_uses_exact_agent_library_and_owns_selected_snapshot(self):
        kit = Path(os.environ['AEHL_SELECTED_AGENT_KIT']).resolve(strict=True)
        manifest = json.loads((kit / 'manifest.json').read_bytes())
        self.assertEqual(manifest['selected_reference'].encode(), RECEIPT)
        self.assertEqual(manifest['selected_root'], str(kit / 'selected-reference'))
        sys.path.insert(0, str(ROOT / 'tools'))
        try:
            from verify_agent_identity import verify
            identity = verify(dylib(kit), manifest['commit'], manifest['build_id'], ROOT / 'agent/Cargo.lock',
                              selected_reference=RECEIPT.decode())
        finally:
            sys.path.pop(0)
        self.assertEqual(identity, json.loads((kit / 'identity.json').read_bytes()))
        self.assertFalse(identity['host_entrypoint_called'])
        check_library(self, kit, True)
        for scenario in ('valid', 'tampered', 'missing', 'symlink', 'root-replacement'):
            with self.subTest(scenario=scenario):
                subprocess.run([sys.executable, '-IBS', str(Path(__file__).resolve()),
                                '--child', str(kit), scenario], check=True, timeout=15)
                for path, digest in manifest['files'].items():
                    self.assertEqual(hashlib.sha256((kit / path).read_bytes()).hexdigest(), digest)

    def test_packaged_launcher_requires_the_same_selected_receipt(self):
        kit = Path(os.environ['AEHL_SELECTED_AGENT_KIT']).resolve(strict=True)
        manifest = json.loads((kit / 'manifest.json').read_bytes())
        spec = importlib.util.spec_from_file_location('selected_agent_launch', kit / 'experiments/addressed_agent/launch.py')
        launch = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(launch)
        launch.ops.OUT = kit
        launch.ops.MANIFEST_SHA = hashlib.sha256((kit / 'manifest.json').read_bytes()).hexdigest()
        launch.artifact()
        owner = ('123:1710000000000001:' + 'd' * 32 +
                 f":{manifest['build_id']}:{manifest['commit']}:true:aarch64-apple-darwin:0.1.0:diagnostics-only-v1\n")
        request = '1710000000000-1-42'
        result = request + '|' + owner.rstrip('\n') + '|' + RECEIPT.decode() + '\n'
        self.assertEqual(launch.verify_completion(manifest, owner, result), request)
        for invalid in (result.replace(':NOT_RUN', ':PASS'), result.replace(':58913:', ':58914:'),
                        result.replace('123:', '456:', 1), request + '|' + owner,
                        result.replace('-1-', '-2-', 1), result + '\n'):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                launch.verify_completion(manifest, owner, invalid)
        ordinary = dict(manifest)
        ordinary.pop('selected_reference')
        self.assertEqual(launch.verify_completion(ordinary, owner, request + '|' + owner), request)
        with self.assertRaises(ValueError):
            launch.verify_completion(ordinary, owner, result)

    @unittest.skipUnless('AEHL_ORDINARY_AGENT_KIT' in os.environ, 'ordinary package not provided')
    def test_ordinary_package_keeps_existing_identity_and_has_no_selected_reader(self):
        kit = Path(os.environ['AEHL_ORDINARY_AGENT_KIT']).resolve(strict=True)
        manifest = json.loads((kit / 'manifest.json').read_bytes())
        self.assertNotIn('selected_reference', manifest)
        self.assertNotIn('selected_root', manifest)
        self.assertFalse((kit / 'selected-reference').exists())
        sys.path.insert(0, str(ROOT / 'tools'))
        try:
            from verify_agent_identity import verify
            identity = verify(dylib(kit), manifest['commit'], manifest['build_id'], ROOT / 'agent/Cargo.lock')
        finally:
            sys.path.pop(0)
        self.assertEqual(identity, json.loads((kit / 'identity.json').read_bytes()))
        self.assertNotIn('selected_reference', identity['identity'])
        self.assertFalse(identity['host_entrypoint_called'])
        check_library(self, kit, False)


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--child':
        child(Path(sys.argv[2]), sys.argv[3])
    else:
        unittest.main()
