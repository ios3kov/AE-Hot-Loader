"""Read-only discovery checks for malformed metadata and pinned effect builds."""

from pathlib import Path
import plistlib
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

from experiments.marker_bridge import discovery


ROOT = Path(__file__).resolve().parents[1]
USER = Path.home() / 'Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore'
SHARED = Path('/Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore')
KIT = ROOT / 'build-ae-hot-loader/third-party/simplest-83dcc93734fd-arm64/Simplest.plugin'


def pascal(value):
    raw = value.encode('mac_roman')
    return bytes([len(raw)]) + raw


def pipl(*, changed=None, omit=None, duplicate=None):
    fields = {
        b'kind': b'eFKT', b'name': pascal('Fixture Name'), b'eMNA': pascal('AEHL Fixture'),
        b'ma64': pascal('FixtureARMEntry'), b'ePVR': struct.pack('>HH', 2, 0),
        b'eSVR': struct.pack('>HH', 13, 25), b'eVER': struct.pack('>I', 524288),
        b'eGLO': struct.pack('>I', 0x02000002), b'eGL2': struct.pack('>I', 0x08001400),
    }
    if changed:
        fields.update(changed)
    if omit:
        del fields[omit]
    records = list(fields.items())
    if duplicate:
        records.append((duplicate, fields[duplicate]))
    return struct.pack('>II', 0, len(records)) + b''.join(
        struct.pack('>4s4sII', b'8BIM', key, 0, len(raw)) + raw + bytes(-len(raw) % 4)
        for key, raw in records)


def resource(payloads, *, kind=b'PiPL', attrs=0, bad_offset=False):
    body = bytearray()
    refs = []
    for rid, raw in payloads:
        position = 0xffffff if bad_offset else len(body)
        refs.append(struct.pack('>hHII', rid, 65535, (attrs << 24) | position, 0))
        body.extend(struct.pack('>I', len(raw)))
        body.extend(raw)
    table = struct.pack('>H4sHH', 0, kind, len(refs) - 1, 10) + b''.join(refs)
    header = struct.pack('>IIII', 256, 256 + len(body), len(body), 28 + len(table))
    return header + bytes(240) + body + header + bytes(8) + struct.pack('>HH', 28, 28 + len(table)) + table


class PiplDecodingTests(unittest.TestCase):
    def test_public_entry_exact_match_and_flags(self):
        data = discovery.read_resource(resource([(16000, pipl())]))
        result = discovery.parse_pipl(data)
        self.assertEqual(result['entry'], 'FixtureARMEntry')
        self.assertEqual(result['match'], 'AEHL Fixture')
        self.assertEqual((result['spec_major'], result['spec_minor']), (13, 25))
        self.assertEqual((result['flags'], result['flags2']), (0x02000002, 0x08001400))
        self.assertTrue(all(result['declared'].values()))

    def test_refuses_ambiguous_and_out_of_bounds_resource_records(self):
        data = pipl()
        for payload in (
            resource([(16000, data)])[:-1],
            resource([(16001, data)]),
            resource([(16000, data), (16001, data)]),
            resource([(16000, data)], kind=b'TEXT'),
            resource([(16000, data)], attrs=1),
            resource([(16000, data)], bad_offset=True),
        ):
            with self.subTest(header=payload[:16].hex()), self.assertRaises(ValueError):
                discovery.read_resource(payload)

    def test_refuses_duplicate_property_wrong_kind_future_abi_and_invalid_entry(self):
        for data in (
            pipl(duplicate=b'ma64'),
            pipl(changed={b'kind': b'AEGP'}),
            pipl(changed={b'ePVR': struct.pack('>HH', 2, 1)}),
            pipl(changed={b'eSVR': struct.pack('>HH', 13, 30)}),
            pipl(changed={b'ma64': pascal('../main')}),
            pipl(changed={b'name': b'\x10Fake'}),
            pipl(omit=b'ma64', changed={b'mi64': pascal('OnlyIntel')}),
            pipl()[:-1],
            pipl() + b'trailing bytes',
        ):
            with self.subTest(data=data[-28:]), self.assertRaises(ValueError):
                discovery.parse_pipl(data)

    def test_directory_refuses_ambiguity_and_ignores_nested_bundles(self):
        with tempfile.TemporaryDirectory() as workspace:
            root = Path(workspace).resolve()
            first, second = root / 'One.plugin', root / 'Two.plugin'
            (root / 'nested' / 'Other.plugin').mkdir(parents=True)
            first.mkdir()
            second.mkdir()
            with patch.object(discovery, 'inspect_bundle',
                              side_effect=lambda p: dict(bundle=str(p), match='same')) as inspect:
                found = discovery.discover(root)
            self.assertCountEqual([call.args[0] for call in inspect.call_args_list], [first, second])
            self.assertEqual(found['effects'], [])
            self.assertEqual({entry['reason'] for entry in found['rejected']}, {'duplicate effect match name'})
            self.assertEqual({entry['bundle'] for entry in found['rejected']}, {str(first), str(second)})

    @unittest.skipUnless(sys.platform == 'darwin', 'the module inspector uses macOS tools')
    def test_x86_only_image_with_valid_arm64_pipl_is_refused(self):
        with tempfile.TemporaryDirectory() as workspace:
            bundle = Path(workspace).resolve() / 'Intel.plugin'
            macos = bundle / 'Contents/MacOS'
            macos.mkdir(parents=True)
            resources = bundle / 'Contents/Resources'
            resources.mkdir()
            (bundle / 'Contents/Info.plist').write_bytes(plistlib.dumps({
                'CFBundlePackageType': 'eFKT', 'CFBundleExecutable': 'Intel', 'CFBundleVersion': '1.0',
            }))
            # The resource advertises ARM, but the MH_BUNDLE is x86_64.
            uuid = struct.pack('<II16s', 0x1b, 24, bytes(range(1, 17)))
            module = macos / 'Intel'
            module.write_bytes(struct.pack('<8I', 0xfeedfacf, 0x01000007, 3, 8, 1, len(uuid), 0, 0) + uuid)
            module.chmod(0o700)
            (resources / 'Intel.rsrc').write_bytes(resource([(16000, pipl())]))
            with self.assertRaisesRegex(ValueError, 'arm64'):
                discovery.inspect_bundle(bundle)


@unittest.skipUnless(sys.platform == 'darwin', 'the module inspector uses macOS tools')
class InstalledEffectDiscoveryTests(unittest.TestCase):
    def check_bundle(self, bundle, match, entry, identity, digest, version, dynamic):
        if not bundle.is_dir():
            self.skipTest(f'{bundle.name} fixture is unavailable')
        result = discovery.inspect_bundle(bundle)
        self.assertEqual(result['match'], match)
        self.assertEqual(result['entry'], entry)
        self.assertEqual(result['uuid'], identity)
        self.assertEqual(result['sha256'], digest)
        self.assertEqual(result['version'], version)
        self.assertEqual(result['dynamic_metadata'], dynamic)
        self.assertEqual(result['runtime'], 'NOT_RUN')
        self.assertEqual(Path(result['module']).parents[2], bundle)
        return result

    def test_rsmb_641(self):
        self.check_bundle(USER / 'RSMB6AE/RSMB64.plugin', 'Smart Motion Blur 3.x', 'mainB',
                          '97ff06cd09c33072ae5f2b5b8e5985a6',
                          '2d675b53129872a37c8e86a702f807bdd8c87003443f31d1beeb100ba0ca4ed2', '6.4.1', False)

    def test_twixtor_811(self):
        self.check_bundle(SHARED / 'Twixtor8AE/TwixtorAE64.plugin', 'Twixtor 45 Lite', 'mainB',
                          '5cf16e49d64d385d871c31dcbe291853',
                          '12017c3df2998d74ea7c1673f6f459555fc4fa96d5496787e922485e8a137ccd', '8.1.1', False)

    def test_sapphire_s_glow_2024_53(self):
        self.check_bundle(SHARED / 'BorisFX/Sapphire Plug-ins/Sapphire Lighting/S_Glow.plugin', 'S_Glow', 'pluginMain',
                          '96769c1661963a25b28f35afff7ad74c',
                          'fce4baa9948be957579c9dca7b06a9baa679e712355d36832edba524b0649851', 'Version 2024.53', False)

    def test_simplest_from_pinned_open_source_kit(self):
        found = self.check_bundle(KIT, 'ADBE Simplest', 'EffectMain', '46ab184e7186320db225129c79dcdc5e',
                                  '20daeb8140a793e9c116b572cfbf43466d5a695badf364ba6736f84770381c8b', '1.0.0', True)
        self.assertEqual(found['eVER'], 524288)
        self.assertEqual(found['version_source'], 'eVER')

    def test_old_twixtor_same_match_is_rejected(self):
        bundle = Path('/Applications/Adobe After Effects 2025/Plug-ins/Twixtor7AE/TwixtorAE64.plugin')
        if not bundle.is_dir():
            self.skipTest('Twixtor 7 fixture is unavailable')
        with self.assertRaises(ValueError):
            discovery.inspect_bundle(bundle)
