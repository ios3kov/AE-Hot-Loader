"""Build and test isolated calibration bundles offline. Never installs or runs AE.

Requires a clean research checkout and the selected SDK. Artifacts are diagnostic
preparation, not an installable hot-loader release or host acceptance evidence.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checks = load("calibration_source_checks", ROOT / "tools/run_research_checks.py")
pipl = load("calibration_pipl", ROOT / "experiments/ordinary_discovery/build_registration_pair.py")
identity = load("calibration_identity", Path(__file__).with_name("identity.py"))


def run_bytes(*command):
    # Existing owned-child runner enforces deadline, output bound and process-group cleanup.
    with tempfile.TemporaryDirectory(prefix="aehl-calibration-command-") as directory:
        log = Path(directory) / "command.log"
        result = checks.run_command(list(command), ROOT, log, timeout=120)
        data = log.read_bytes()
        if result["status"] != "PASS":
            raise subprocess.CalledProcessError(result.get("returncode") or 1, command, output=data)
        return data


def run(*command):
    return run_bytes(*command).decode("utf-8", errors="strict")


def marker_pipl(name, match):
    # PF_OutFlag_NON_PARAM_VARY, checked against the SDK in MarkerEffect.cpp.
    return pipl.pipl(name, match, out_flags=4)


def compiled_pipl(dump):
    # DeRez comments can contain arbitrary bytes from the resource. Parse only
    # its ASCII hex literals, and leave text-only command decoding strict.
    return bytes.fromhex(b"".join(re.findall(rb'\$"([0-9A-Fa-f ]+)"', dump)).decode("ascii"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sdk_files(root):
    paths = sorted(p for parent in ("Headers", "Resources") for p in (root / parent).rglob("*") if p.is_file())
    if any(p.is_symlink() for p in paths):
        raise ValueError("SDK contains symlinks")
    return {p.relative_to(root).as_posix(): sha(p) for p in paths}


def cpp(value):
    # JSON string literal is a C++ literal here; never used as shell escaping.
    return json.dumps(value, ensure_ascii=True)


def write_profiles(output, pairs):
    # Emit only validated numeric values, never plug-in names or arbitrary source text.
    with (output / "GenericProfiles.inc").open("x", encoding="ascii") as stream:
        for index, (flags, flags2) in enumerate(pairs):
            if any(type(value) is not int or not 0 <= value < 2**32 for value in (flags, flags2)):
                raise ValueError("invalid class flags")
            stream.write(f"AEHL_PROFILE({index}, 0x{flags:08x}U, 0x{flags2:08x}U)\n")


def write_slotset(output, slots, build):
    with (output / "GenericSlots.hpp").open("x") as stream:
        stream.write("#pragma once\n#include <cstdint>\nnamespace generic_slots {\n"
                     "struct Slot { const char *module,*sha256,*name,*match,*build; std::uint32_t flags,flags2; };\n"
                     "inline constexpr Slot slots[]{\n")
        for slot in slots:
            values = [cpp(slot[k]) for k in ("module", "sha256", "name", "match")]
            values += [cpp(build), str(slot["flags"]) + "u", str(slot["flags2"]) + "u"]
            stream.write("{" + ", ".join(values) + "},\n")
        stream.write("};\n}\n")


def config_line(key, value):
    if key.endswith(("_flags", "_flags2")):
        if type(value) is not int or not 0 <= value < 2**32:
            raise ValueError("invalid flag word")
        return f"static constexpr unsigned {key} = {value}u;\n"
    return "static constexpr const char* " + key + " = " + cpp(value) + ";\n"


def make_bundle(root, output, sdk, stem, data, dump_name):
    """Assemble resources before signing. Only the observer lacks effect metadata."""
    bundle = root / (stem + ".plugin"); contents = bundle / "Contents"
    (contents / "MacOS").mkdir(parents=True); (contents / "Resources").mkdir()
    (contents / "Info.plist").write_bytes(plistlib.dumps({
        "CFBundleExecutable": stem, "CFBundleName": stem, "CFBundleIdentifier": "com.os3kov.AEHotLoader.Calibration." + stem,
        "CFBundlePackageType": "eFKT" if data is not None else "AEgx", "CFBundleSignature": "FXTC",
        "CFBundleVersion": "1", "LSRequiresCarbon": True}))
    resource = output / (stem + ".r")
    if data is not None:
        resource.write_text("data 'PiPL' (16000) {\n" + "\n".join(
            '$"' + data[i:i+32].hex() + '"' for i in range(0, len(data), 32)) + "\n};\n")
    else:
        resource.write_text('#include "AE_General.r"\nresource \'PiPL\' (16000) {{\n'
            'Kind { AEGP }, Name { "' + stem + '" }, Category { "General Plugin" },\n'
            'CodeMacARM64 { "EntryPointFunc" }\n}};\n')
    run("Rez", "-useDF", "-i", str(sdk / "Resources"), str(resource), "-o", str(contents / "Resources" / (stem + ".rsrc")))
    if data is not None:
        # Independently read the compiled resource, not the generated .r text.
        dump = run_bytes("DeRez", "-useDF", "-only", "PiPL", str(contents / "Resources" / (stem + ".rsrc")))
        dump_path = output / dump_name
        dump_path.write_bytes(dump); dump_path.chmod(0o600)
        compiled = compiled_pipl(dump)
        if compiled != data:
            raise RuntimeError("compiled marker PiPL differs from the selected resource identity")
    return bundle


def pipl_guest(selected, output, sdk, commit, shell_run):
    """Build a separate PiPL-only guest. Its private directory never enters MediaCore."""
    guest_run = uuid.uuid4().hex
    if guest_run[:12] in (shell_run[:12], "7666fbbb5bc6"):
        raise ValueError("guest identity collision")
    stem = "AEHLMarker" + guest_run[:12]
    name = "AEHL Marker " + guest_run[:12]
    match = identity.marker_match(guest_run)
    build = commit + ":" + guest_run
    seed = int(guest_run[:6], 16)
    private = output / "private"
    private.mkdir(mode=0o700)
    data = marker_pipl(name, match)
    bundle = make_bundle(private, output, sdk, stem, data, "guest-pipl-derez.bin")
    binary = bundle / "Contents/MacOS" / stem
    exports = ["_EffectMain", "_AEHL_MarkerBuildIdentity", "_AEHL_MarkerStartupState"]
    run(*compiler(sdk / "Headers", output), "-bundle", "-fvisibility=hidden",
        "-Wl," + ",".join("-exported_symbol," + symbol for symbol in exports),
        "-DAEHL_RESOURCE_ONLY_MARKER=1", "-DAEHL_REFERENCE_QUEUE=1",
        "-DAEHL_BUILD_ID=" + cpp(build), "-DAEHL_MARKER_SEED=" + str(seed) + "u",
        "-DAEHL_MARKER_NAME=" + cpp(name), "-DAEHL_MARKER_MATCH=" + cpp(match),
        str(Path(__file__).with_name("MarkerEffect.cpp")), "-o", str(binary))
    run("codesign", "--force", "--sign", "-", str(bundle))
    run("codesign", "--verify", "--strict", str(bundle))
    if {line.split()[-1] for line in run("nm", "-arch", "arm64", "-gU", str(binary)).splitlines()} != set(exports):
        raise ValueError("unexpected PiPL-only guest ABI")
    files = {}
    for path in sorted(bundle.rglob("*")):
        if path.is_file():
            path.chmod(0o500 if path == binary else 0o400)
            files[path.relative_to(bundle).as_posix()] = sha(path)
        else:
            path.chmod(0o700)
    bundle.chmod(0o700)
    selected._bundle(bundle, files, stem, "com.os3kov.AEHotLoader.Calibration." + stem,
                     data, hashlib.sha256(data).hexdigest(), 0x8001)
    selection = dict(build_id=guest_run, source_commit=commit, scan_root=str(private),
                     selected=str(bundle), match=match, files=files)
    with (output / "SelectedReferenceConfig.hpp").open("x", encoding="utf-8") as stream:
        stream.write(selected.header(selection, agent=True))
    return (dict(bundle=bundle.name, files=files), seed,
            dict(calibration_guest_build=build, calibration_guest_match=match,
                 calibration_guest_module=str(binary), calibration_guest_sha256=sha(binary)))


def compiler(headers, output):
    return ["clang++", "-std=c++17", "-arch", "arm64", "-mmacosx-version-min=12.0", "-Wall", "-Wextra", "-Werror",
              "-I" + str(headers), "-I" + str(headers / "SP"), "-I" + str(output)]


def check_generic(generic, source, spec, binary, slot):
    with tempfile.TemporaryDirectory(prefix="aehl-slot-") as temp:
        root = Path(temp).resolve() / "private"
        bundle = generic.copy_bundle(source, spec, root)
        if generic.selection(bundle, Path(spec["bundle"]).parent) != spec:
            raise ValueError("offline selection changed")
        module = bundle / Path(spec["module"]).relative_to(spec["bundle"])
        fields = [str(spec[k]) for k in ("entry", "sha256", "uuid", "version", "match", "name",
                                         "flags", "flags2", "eVER")]
        if any("=" in key for key in spec["files"]):
            raise ValueError("ambiguous capture test argument")
        return run(str(binary), str(slot), str(module), str(root), bundle.name, *fields,
                   "unused", "dynamic" if spec["dynamic_metadata"] else "pipl", "inspect",
                   *(f"{key}={digest}" for key, digest in sorted(spec["files"].items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, required=True, help="SDK 25.6_61 Examples directory")
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--reference-queue", action="store_true",
                        help="one normal-startup Dynamic marker, two frames and a disabled control")
    parser.add_argument("--reuse-native-baselines", action="store_true",
                        help="reproduce the pinned native references offline before using this universal slot")
    parser.add_argument("--native-motion", type=Path, help="installed .plugin bundle for a native motion reference")
    parser.add_argument("--class-catalog", type=Path,
                        help="extend the built-in pick-render classes using the inventory from classes.py")
    parser.add_argument("--pick-render", action="store_true",
                        help="choose a compatible absent effect after ready, apply and render it twice")
    parser.add_argument("--isolate-glow", action="store_true",
                        help="require guest absence before publishing the private glow candidate")
    parser.add_argument("--native-pair", nargs=2, type=Path, metavar=("RETIME", "GLOW"))
    parser.add_argument("--scene-pair", action="store_true", help="exercise two prebuilt slots in one process")
    parser.add_argument("--scene", choices=("retime", "glow"), help="native reference scene")
    parser.add_argument("--runtime-slot", choices=("motion", "opacity", "universal", "project", "slotset"),
                        help="select a class-compatible guest only after the observed process reports ready")
    parser.add_argument("--generic", choices=("motion", "opacity"), help="generic slot and test scene")
    parser.add_argument("--generic-bundle", type=Path, help="canonical absolute path to an effect .plugin")
    parser.add_argument("--generic-auto", action="store_true", help="select the sole reviewed test candidate automatically")
    parser.add_argument("--compatibility", choices=("pipl", "rsmb"), help="PiPL-only bridge or native RSMB motion")
    parser.add_argument("--skeleton", choices=("native", "bridge"), help="isolated SDK Gain comparison")
    parser.add_argument("--skeleton-kit", type=Path, help="private Skeleton build matching the pinned receipt")
    parser.add_argument("--simplest", choices=("native", "bridge", "absence", "hot", "project"),
                        help="Simplest reference, startup observation, post-launch install or two-session project")
    parser.add_argument("--simplest-kit", type=Path, help="reviewed Simplest directory containing files.sha256")
    parser.add_argument("--bridge-marker", type=Path, metavar="KIT",
                        help="reference queue through a separate shell and the preserved 7666 guest")
    parser.add_argument("--trace-identity", action="store_true", help="enable inert register boundary sentinels and bounded own-key repeat; never a private call")
    parser.add_argument("--discriminate-registration-route", action="store_true",
                        help="give resource PiPL a distinct match name; read-only startup experiment, no trace/Apply/render")
    parser.add_argument("--resource-only-marker", action="store_true",
                        help="omit metadata entry implementation/export; requires read-only route discriminator")
    parser.add_argument("--leased-match", action="store_true", help="one NOLOAD provider metadata/call lease; no debugger")
    parser.add_argument("--snapshot-match", action="store_true", help="opt-in bounded PRE/POST self-copy; requires --leased-match")
    parser.add_argument("--terminal-reader", action="store_true", help="prepare SIGSTOP-gated selected Match; requires snapshots; AE runner refuses this profile")
    parser.add_argument("--guarded-idle", action="store_true", help="prepare guarded restore/continue Idle; requires terminal reader; AE runtime NOT ADMITTED")
    parser.add_argument("--run-id", help="fresh 32-character lowercase hex identity for a concrete prospective installation")
    parser.add_argument("--prospective-host", type=Path, help="future authorized host executable; this argument performs no host operation")
    parser.add_argument("--prospective-module", type=Path, help="future exact observer executable location; no installation")
    args = parser.parse_args()
    if bool(args.simplest) != bool(args.simplest_kit) or (
            args.simplest and (not args.reference_queue or args.skeleton or args.skeleton_kit or args.bridge_marker)):
        parser.error("use --reference-queue --simplest native|bridge|absence|hot|project --simplest-kit PATH without another guest")
    if args.simplest:
        simplest = load("simplest_kit", ROOT / "experiments/marker_bridge/simplest.py")
        if args.simplest_kit.absolute() != simplest.KIT:
            parser.error("expected the reviewed Simplest kit directory")
    if bool(args.skeleton) != bool(args.skeleton_kit) or (
            args.skeleton and (args.bridge_marker or not args.reference_queue)):
        parser.error("use --reference-queue --skeleton native|bridge --skeleton-kit PATH without --bridge-marker")
    slotset = args.runtime_slot == "slotset"
    if args.native_pair:
        if args.native_motion or args.scene or args.scene_pair or slotset or not all(p.is_absolute() for p in args.native_pair):
            parser.error("--native-pair requires two absolute paths and no other profile")
        args.native_motion = args.native_pair[0]
    if args.scene_pair and not (slotset and args.generic_auto):
        parser.error("--scene-pair requires --runtime-slot slotset --generic-auto")
    if args.class_catalog and not args.pick_render:
        parser.error("--class-catalog requires --pick-render")
    if args.pick_render and (not slotset or args.generic_auto or args.isolate_glow or args.scene_pair):
        parser.error("--pick-render requires --runtime-slot slotset and manual selection")
    if args.isolate_glow and not (slotset and args.generic_auto):
        parser.error("--isolate-glow requires --runtime-slot slotset --generic-auto")
    paired = args.scene_pair or bool(args.native_pair)
    if paired:
        pair_kit = load("scene_pair_kit", ROOT / "experiments/marker_bridge/scene_pair.py")
    if slotset:
        args.runtime_slot = "universal"
    if args.scene and not args.native_motion:
        parser.error("--scene requires --native-motion")
    project_panel = args.runtime_slot == "project"
    if project_panel:
        if args.generic_auto:
            parser.error("project panel requires explicit user selection")
        args.runtime_slot = "universal"
    if args.reuse_native_baselines and (slotset or project_panel or args.runtime_slot != "universal"):
        parser.error("--reuse-native-baselines requires --runtime-slot universal")
    if args.native_motion:
        if args.compatibility or not args.native_motion.is_absolute():
            parser.error("--native-motion expects a single absolute bundle path")
        args.compatibility = "native-motion"
    if args.compatibility and (not args.reference_queue or args.skeleton or args.simplest or args.bridge_marker):
        parser.error("use --reference-queue --compatibility pipl|rsmb without another guest")
    if args.runtime_slot:
        if args.generic or args.generic_bundle:
            parser.error("a runtime slot cannot include a guest")
        args.generic = args.runtime_slot
    if (bool(args.generic) != bool(args.generic_bundle or args.runtime_slot) or args.generic_auto and not args.generic
            or args.generic and (not args.reference_queue or args.compatibility or args.skeleton or args.simplest or args.bridge_marker)):
        parser.error("use --reference-queue --generic motion|opacity --generic-bundle PATH without another guest")
    marker_bridge = args.bridge_marker or args.compatibility == "pipl"
    if args.bridge_marker and not args.reference_queue:
        parser.error("--bridge-marker requires --reference-queue")
    if args.reference_queue:
        if any((args.trace_identity, args.discriminate_registration_route, args.resource_only_marker,
                args.leased_match, args.snapshot_match, args.terminal_reader, args.guarded_idle,
                args.prospective_host, args.prospective_module)):
            parser.error("reference mode cannot mix alternate instrumentation or installation paths")
        live = load("reference_live", ROOT / "experiments/startup_calibration/run.py")
        args.run_id = args.run_id or uuid.uuid4().hex
        stem = "AEHLCalibration" + args.run_id[:12]
        args.prospective_host = live.HOST
        args.prospective_module = (live.PLUGIN_ROOT / ("AEHLStartupCalibration-" + args.run_id[:12]) /
                                   (stem + ".plugin") / "Contents/MacOS" / stem)
    if args.guarded_idle and not args.terminal_reader:
        parser.error("guarded Idle requires terminal reader")
    if args.terminal_reader and not args.snapshot_match:
        parser.error("terminal reader requires selected snapshot Match")
    if args.snapshot_match and not args.leased_match:
        parser.error("snapshot Match requires the explicit leased Match profile")
    if args.leased_match and (args.trace_identity or args.discriminate_registration_route):
        parser.error("leased Match requires the plain read-only, non-debugger profile")
    if args.leased_match:
        lease_profile = load("lease_profile", ROOT / "experiments/module_lease/collect.py")
        lease_profile.provider_profile(lease_profile.PROVIDER.read_bytes())
    if args.discriminate_registration_route and args.trace_identity:
        parser.error("route discriminator must run without debugger trace sentinels")
    if args.resource_only_marker and not args.discriminate_registration_route:
        parser.error("resource-only marker requires the explicit route discriminator")
    if bool(args.prospective_host) != bool(args.prospective_module):
        parser.error("prospective host and observer location must be supplied together")
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        parser.error("offline native artifact builder requires macOS arm64")
    source = checks.source_identity(ROOT, args.expected_commit)
    sdk = args.sdk.resolve(strict=True); headers = sdk / "Headers"
    pins = sdk_files(sdk)
    if pins.get("Headers/AE_GeneralPlug.h") != "30d12ec3eb5af1a902c7414053b1be1da0204b226e0b1cdc71272be1e137000c" or \
       pins.get("Headers/AE_Effect.h") != "5432df9bb447cefce2f96c1477d6beccd4686b7236d460c803beab76dae1d537":
        parser.error("selected SDK header identity does not match")
    run_id = args.run_id or uuid.uuid4().hex
    if len(run_id) != 32 or any(c not in "0123456789abcdef" for c in run_id):
        parser.error("run ID must be32 lowercase hex characters")
    output = ROOT / "build-ae-hot-loader" / ("startup-calibration-" + run_id)
    output.mkdir(parents=True, exist_ok=False, mode=0o700); output.chmod(0o700)
    control = output / "control"; control.mkdir(mode=0o700); control.chmod(0o700)
    marker = "AEHLMarker" + run_id[:12]; observer = "AEHLCalibration" + run_id[:12]
    match = identity.marker_match(run_id)
    resource_match = identity.resource_match(run_id, args.discriminate_registration_route)
    build = source["commit"] + ":" + run_id
    token = uuid.uuid4().hex
    seed = int(run_id[:6], 16)
    bundles = []
    observer_module = output / (observer + ".plugin") / "Contents/MacOS" / observer
    config = {"calibration_build": build, "calibration_token": token,
              "calibration_executable": str(output / "unconfigured-owned-host"),
              "calibration_module": str(observer_module), "calibration_control": str(control),
              "calibration_match": match, "calibration_name": "AEHL Marker " + run_id[:12],
              "calibration_fixture": "AEHL Calibration " + run_id[:12]}
    if marker_bridge:
        if run_id.startswith("7666fbbb5bc6"):
            parser.error("bridge must have a distinct identity")
        discovery = ROOT / "experiments/ordinary_discovery"
        sys.path.insert(0, str(discovery))
        try:
            selected = load("bridge_selection", discovery / "selected_module.py")
        finally:
            sys.path.pop(0)
        if args.compatibility == "pipl":
            guest, seed, guest_config = pipl_guest(selected, output, sdk, source["commit"], run_id)
        else:
            guest, seed, guest_config = selected.stage_bridge_marker(args.bridge_marker, output)
        match = resource_match = "AEHL.B." + run_id[:24]
        config.update(guest_config, calibration_match=match, calibration_name="AEHL Bridge " + run_id[:12])
    if args.generic:
        bridge_dir = ROOT / "experiments/marker_bridge"
        generic = load("generic_kit", bridge_dir / "generic.py")
        if args.runtime_slot:
            if paired:
                slot = pair_kit.prepare_runtime(output)
            elif args.pick_render:
                classes = generic.load_catalog(args.class_catalog)
                slot = generic.prepare_runtime(output, args.generic, args.generic_auto, class_catalog=classes)
                write_profiles(output, generic.catalog_pairs(slot))
            else:
                slot = generic.prepare_runtime(output, args.generic, args.generic_auto)
            flags, flags2 = slot["generic_flags"], slot["generic_flags2"]
        else:
            slot = generic.prepare(args.generic_bundle, output, args.generic, args.generic_auto)
            candidate = slot["generic_guest"]
            flags, flags2 = candidate["flags"], candidate["flags2"]
            config.update({"calibration_guest_" + k: candidate[k] for k in ("module", "sha256", "version", "match")})
        match = resource_match = "AEHL.G." + run_id[:24]
        config.update(calibration_match=match, calibration_name="AEHL Slot " + run_id[:12])
        if project_panel:
            slot["generic_project"] = True
            config["calibration_fixture"] = "AEHL Calibration cacc3aa1416c"
            palette = ROOT / "ui/GenericProject.jsx"
            if sha(palette) != source["tracked_sha256"]["ui/GenericProject.jsx"]:
                raise ValueError("project panel changed")
            with (output / "GenericProject.hpp").open("x") as stream:
                stream.write("#pragma once\nstatic constexpr const char* generic_project_panel = " +
                             cpp(palette.read_text(encoding="utf-8")) + ";\n")
        panel = ROOT / "ui/EffectPicker.jsx"
        if sha(panel) != source["tracked_sha256"]["ui/EffectPicker.jsx"]:
            raise ValueError("panel changed")
        with (output / "EffectPicker.hpp").open("x") as stream:
            stream.write("#pragma once\nstatic constexpr const char* effect_picker = " +
                         cpp(panel.read_text(encoding="utf-8")) + ";\n")
    if args.compatibility == "rsmb":
        config.update({"calibration_guest_" + k: v for k, v in live.RSMB_GUEST.items()})
    if args.native_motion:
        discovery = load("motion_discovery", ROOT / "experiments/marker_bridge/discovery.py")
        motion_guest = discovery.inspect_bundle(args.native_motion)
        config.update({"calibration_guest_" + k: motion_guest[k]
                       for k in ("module", "match", "version", "sha256", "uuid", "entry")})
        if args.scene or paired:
            config.update({"calibration_guest_" + k: motion_guest[k] for k in ("flags", "flags2")})
        if paired:
            second_guest = discovery.inspect_bundle(args.native_pair[1])
            config.update({"calibration_second_" + k: second_guest[k]
                           for k in ("module", "match", "version", "sha256", "uuid", "entry", "flags", "flags2")})
    if args.prospective_host:
        if not args.prospective_host.is_absolute() or not args.prospective_module.is_absolute():
            parser.error("prospective paths must be absolute")
        config["calibration_executable"] = str(args.prospective_host.resolve(strict=True))
        config["calibration_module"] = str(args.prospective_module.resolve())
    if args.simplest in ("hot", "project"):
        panel = ROOT / "ui/Simplest.jsx"
        if sha(panel) != source["tracked_sha256"]["ui/Simplest.jsx"]:
            raise ValueError("panel changed")
        with (output / "SimplestPanel.hpp").open("x") as stream:
            stream.write("#pragma once\nstatic constexpr const char* simplest_panel = " +
                         cpp(panel.read_text(encoding="utf-8")) + ";\n")
    if args.skeleton or args.simplest:
        sample = simplest if args.simplest else load("gain_kit", ROOT / "experiments/marker_bridge/skeleton.py")
        stage_mode = "bridge" if args.simplest in ("absence", "hot", "project") else args.simplest or args.skeleton
        sample_bundle = sample.stage(args.simplest_kit or args.skeleton_kit, output, stage_mode)
        sample_binary = sample_bundle / sample.BINARY
        native = (args.simplest or args.skeleton) == "native"
        sample_match = "ADBE " + sample_bundle.stem
        if native:
            marker = sample_bundle.stem
        prefix = "AEHL.O." if args.simplest else "AEHL.S."
        label = "AEHL Opacity " if args.simplest else "AEHL Gain "
        match = resource_match = sample_match if native else prefix + run_id[:24]
        config.update(calibration_match=match, calibration_name=marker if native else label + run_id[:12],
                      calibration_guest_match=sample_match, calibration_guest_sha256=sample.FILES[sample.BINARY])
        if args.simplest in ("bridge", "absence", "hot", "project"):
            reference = load("opacity_reference", Path(__file__).with_name("reference.py"))
            native_frames = simplest.native_frames(pins, reference)
    config["calibration_marker_module"] = str(Path(config["calibration_module"]).parents[2].parent /
        (marker + ".plugin") / "Contents/MacOS" / marker)
    config["calibration_marker_sha256"] = "0" * 64
    if args.skeleton or args.simplest:
        config["calibration_guest_module"] = config["calibration_marker_module"] if native else str(sample_binary)
        if native:
            config["calibration_marker_sha256"] = config["calibration_guest_sha256"]
    (output / "CalibrationConfig.hpp").write_text("#pragma once\n" + "".join(
        config_line(key, value) for key, value in config.items()) +
        "static constexpr unsigned calibration_seed = " + str(seed) + "u;\n")
    (output / "CalibrationConfig.hpp").chmod(0o600)
    common = compiler(headers, output)
    if args.generic:
        # The engine has no generated headers, scene, class or session inputs.
        engine = output / "GenericBridge.o"
        engine_cmd = [v for v in common if v != "-I" + str(output)]
        engine_cmd += ["-fvisibility=hidden", "-DAEHL_GENERIC_BRIDGE=1", "-DAEHL_REFERENCE_QUEUE=1",
                       *(["-DAEHL_GENERIC_UNIVERSAL=1"] if args.generic == "universal" else []),
                       *(["-DAEHL_GENERIC_SLOTSET=1"] if slotset else []),
                       *(["-DAEHL_CLASS_CATALOG=1", "-DAEHL_CATALOG_ENGINE=1"] if args.pick_render else []),
                       "-c", str(bridge_dir / "GenericBridge.cpp"), "-o", str(engine)]
        run(*engine_cmd)
        slot.update(generic_engine_sha256=sha(engine), generic_engine_command=engine_cmd)
    snapshot_record = None
    if args.snapshot_match:
        prep = load("snapshot_prepare", ROOT / "experiments/match_snapshot/prepare.py")
        images = {name: prep.Image(path, pin) for name, (path, pin) in prep.INPUTS.items()}
        ranges = prep.manifest(images)
        digest = prep.write_header(images, ranges, output / "MatchSnapshotConfig.hpp")
        snapshot_record = {"digest": digest, "ranges": ranges,
                           "images": {name: {"sha256": im.digest, "uuid": im.uuid}
                                      for name, im in images.items()},
                           "header_sha256": sha(output / "MatchSnapshotConfig.hpp")}
        common += ["-DAEHL_SNAPSHOT_MATCH=1", "-I" + str(ROOT / "experiments/match_snapshot")]
    if args.terminal_reader:
        common += ["-DAEHL_TERMINAL_READER=1", "-O0", "-fno-omit-frame-pointer", "-fno-optimize-sibling-calls"]
    if args.guarded_idle:
        common += ["-DAEHL_GUARDED_IDLE=1"]
    if args.leased_match:
        common += ["-DAEHL_LEASED_MATCH=1"]
    if args.trace_identity:
        common += ["-DAEHL_TRACE_IDENTITY=1"]
    if args.discriminate_registration_route:
        common += ["-DAEHL_REGISTRATION_ROUTE_RESOURCE_MATCH=" + cpp(resource_match)]
    if args.resource_only_marker:
        common += ["-DAEHL_RESOURCE_ONLY_MARKER=1"]
    targets = [
        (marker, "MarkerEffect.cpp", ["_EffectMain", "_AEHL_MarkerBuildIdentity", "_PluginDataEntryFunction2", "_AEHL_MarkerStartupState"]),
        (observer, "CalibrationObserver.cpp", ["_EntryPointFunc", "_AEHL_CalibrationBuildIdentity"])]
    if slotset:
        slot["slotset"] = []
        profiles = generic.catalog_pairs(slot)
        targets = [targets[0]] * len(profiles) + targets[1:]
    for index, (stem, source_name, exports) in enumerate(targets):
        exports = exports.copy()
        if slotset and stem == marker:
            flags, flags2 = profiles[index]
            suffix = str(index) if index else ""
            slot_name = config["calibration_name"] + suffix
            slot_match = generic.slot_match(run_id, index)
            slot_stem = marker + suffix
        if stem == marker and (args.skeleton == "native" or args.simplest == "native"):
            # The exact signed guest is the reference. Never rebuild it or
            # change its resource, identity, exports or signature in this kit.
            dump = run_bytes("DeRez", "-useDF", "-only", "PiPL", str(sample_bundle / "Contents/Resources" / (stem + ".rsrc")))
            if hashlib.sha256(compiled_pipl(dump)).hexdigest() != sample.PIPL:
                raise RuntimeError(f"compiled {stem} PiPL differs from the reviewed resource")
            resource_proof = {"status": "PASS", "match": match, "pipl_sha256": sample.PIPL}
            bundles.append({"bundle": sample_bundle.name, "binary_sha256": sha(sample_binary),
                            "build_id": stem + ":" + sample.RECEIPT, "files": sample.FILES,
                            "exports": run("nm", "-arch", "arm64", "-gU", str(sample_binary)),
                            "dependencies": run("otool", "-L", str(sample_binary)),
                            "load_commands": run("otool", "-l", str(sample_binary))})
            continue
        if stem == marker and args.skeleton == "bridge":
            exports += ["_AEHL_BridgeConnect", "_AEHL_BridgeCounter"]
        if stem == marker and args.simplest in ("bridge", "absence", "hot", "project"):
            exports = list(simplest.EXPORTS)
        if stem == marker and args.generic:
            exports += ["_AEHL_GenericConnect", "_AEHL_GenericState"]
        if stem == marker and marker_bridge:
            exports += ["_AEHL_BridgeConnect", "_AEHL_BridgeState"]
        if stem == marker and args.resource_only_marker:
            exports.remove("_PluginDataEntryFunction2")
        if args.trace_identity:
            exports = exports + (["_AEHL_TraceMarkerBoundary"] if stem == marker else ["_AEHL_TraceReaderBoundary"])
        data = marker_pipl(config["calibration_name"], resource_match) if stem == marker else None
        if stem == marker and args.generic:
            data = pipl.pipl(slot_name if slotset else config["calibration_name"], slot_match if slotset else match,
                             out_flags=flags, out_flags2=flags2)
        executable = slot_stem if slotset and stem == marker else stem
        dump_name = f"marker-{index}-pipl-derez.bin" if executable != stem else "marker-pipl-derez.bin"
        bundle = make_bundle(output, output, sdk, executable, data, dump_name)
        contents = bundle / "Contents"
        if stem == marker and not index:
            resource_proof = {"status": "PASS", "match": resource_match,
                              "pipl_sha256": hashlib.sha256(data).hexdigest()}
        binary = contents / "MacOS" / executable
        source_path = Path(__file__).with_name(source_name)
        if stem == marker and args.generic:
            source_path = bridge_dir / "GenericSlot.cpp"
        if stem == marker and marker_bridge:
            source_path = ROOT / "experiments/marker_bridge/BridgeEffect.cpp"
        if stem == marker and args.skeleton == "bridge":
            source_path = ROOT / "experiments/marker_bridge/GainBridge.cpp"
        if stem == marker and args.simplest in ("bridge", "absence", "hot", "project"):
            source_path = ROOT / "experiments/marker_bridge/SimplestBridge.cpp"
        command = common + ["-bundle", "-fvisibility=hidden", "-Wl," + ",".join("-exported_symbol," + name for name in exports),
                  "-DAEHL_BUILD_ID=" + cpp(build), "-DAEHL_MARKER_SEED=" + str(seed) + "u",
                  str(source_path), "-o", str(binary)]
        if stem == marker:
            command += ["-DAEHL_MARKER_NAME=" + cpp(slot_name if slotset else config["calibration_name"]),
                        "-DAEHL_MARKER_MATCH=" + cpp(slot_match if slotset else match)]
        if args.reference_queue:
            command.append("-DAEHL_REFERENCE_QUEUE=1")
        if args.simplest:
            command.append("-DAEHL_SIMPLEST=1")
            if not native:
                command.append("-DAEHL_SIMPLEST_BRIDGE=1")
            if args.simplest in ("absence", "hot", "project"):
                command.append("-DAEHL_SIMPLEST_" + args.simplest.upper() + "=1")
        if args.generic:
            command += ["-DAEHL_GENERIC_BRIDGE=1", "-I" + str(bridge_dir)]
            if args.generic == "universal":
                command.append("-DAEHL_GENERIC_UNIVERSAL=1")
                if slotset:
                    command.append("-DAEHL_GENERIC_SLOTSET=1")
                    if args.pick_render:
                        command.append("-DAEHL_CLASS_CATALOG=1")
            if stem == marker:
                command += [str(engine), "-DAEHL_GENERIC_FLAGS=" + str(flags) + "u",
                            "-DAEHL_GENERIC_FLAGS2=" + str(flags2) + "u",
                            "-DAEHL_GENERIC_VERSION=0x8001"]
            else:
                command.append("-DAEHL_RSMB_MOTION=1" if args.generic != "opacity" else "-DAEHL_SIMPLEST=1")
                if args.runtime_slot:
                    command.append("-DAEHL_GENERIC_RUNTIME=1")
                if project_panel:
                    command.append("-DAEHL_GENERIC_PROJECT=1")
        if args.compatibility:
            command.append("-DAEHL_PIPL_BRIDGE=1" if marker_bridge else "-DAEHL_RSMB_MOTION=1")
            if args.native_motion:
                command.append("-DAEHL_NATIVE_MOTION=1")
                if args.scene:
                    command.append("-DAEHL_SCENE_" + args.scene.upper() + "=1")
        if marker_bridge:
            command += ["-DAEHL_MARKER_BRIDGE=1", "-I" + str(ROOT / "agent/native")]
        if args.skeleton:
            command.append("-DAEHL_SKELETON=1")
            if not native:
                command.append("-DAEHL_SKELETON_BRIDGE=1")
        if paired:
            command.append("-DAEHL_SCENE_PAIR=1")
        if (args.isolate_glow or args.pick_render) and stem == observer:
            command.append("-DAEHL_REQUIRE_ABSENCE=1")
            if args.pick_render:
                command.append("-DAEHL_PICK_RENDER=1")
        compile_log = run(*command)
        run("codesign", "--force", "--sign", "-", str(bundle)); run("codesign", "--verify", "--strict", str(bundle))
        actual_exports = run("nm", "-arch", "arm64", "-gU", str(binary))
        if {line.split()[-1] for line in actual_exports.splitlines()} != set(exports):
            raise RuntimeError("unexpected exported ABI")
        bundles.append({"bundle": bundle.relative_to(output).as_posix(), "binary_sha256": sha(binary),
                        "build_id": build, "command": command, "compile_log": compile_log,
                        "exports": actual_exports, "dependencies": run("otool", "-L", str(binary)),
                        "load_commands": run("otool", "-l", str(binary)),
                        "files": {p.relative_to(bundle).as_posix(): sha(p) for p in sorted(bundle.rglob("*")) if p.is_file()}})
        if slotset and stem == marker:
            root = Path(config["calibration_marker_module"]).parents[3]
            module = root / bundle.name / "Contents/MacOS" / executable
            slot["slotset"].append(dict(flags=flags, flags2=flags2, name=slot_name, match=slot_match,
                                        module=str(module), sha256=sha(binary), bundle=bundles[-1],
                                        pipl_sha256=hashlib.sha256(data).hexdigest()))
            if len(slot["slotset"]) == len(profiles):
                write_slotset(output, slot["slotset"], build)
        if stem == marker and not index:
            config["calibration_marker_sha256"] = sha(binary)
            (output / "CalibrationConfig.hpp").write_text("#pragma once\n" + "".join(
                config_line(key, value) for key, value in config.items()) +
                "static constexpr unsigned calibration_seed = " + str(seed) + "u;\n")
    if slotset:
        bundles.insert(1, bundles.pop())  # Keep the observer in its original manifest position.
    results = {}
    tests = [("adapter", ROOT / "tests/startup_marker_adapter.cpp"), ("inert", ROOT / "tests/startup_calibration_inert.cpp"),
             ("backend", ROOT / "tests/startup_calibration_backend.cpp"), ("frame", ROOT / "tests/startup_frame_capture.cpp"),
             ("request", ROOT / "tests/startup_request_diagnostics.cpp"),
             ("recorded_match", ROOT / "tests/startup_recorded_match.cpp")]
    if args.generic:
        tests[0] = ("generic_capture", ROOT / "tests/generic_bridge.cpp")
        if args.generic == "universal":
            tests.append(("generic_capability_matrix", ROOT / "tests/generic_capability_matrix.cpp"))
    if slotset:
        tests.append(("generic_class_matrix", ROOT / "tests/generic_class_matrix.cpp"))
    if project_panel:
        tests.append(("generic_project_host", ROOT / "tests/generic_project_host.cpp"))
    if args.compatibility == "rsmb":
        tests.append(("rsmb_refusal", ROOT / "tests/pipl_rsmb_refusal.cpp"))
    if marker_bridge:
        tests[0] = ("bridge", ROOT / "tests/marker_bridge.cpp")
    if args.skeleton:
        tests[0] = ("gain", ROOT / "tests/gain_bridge.cpp")
    if args.simplest == "native":
        # This stage verifies the guest statically. Never dlopen it in the marker adapter.
        tests = tests[1:]
    if args.simplest in ("bridge", "absence", "hot", "project"):
        tests[0] = ("simplest_bridge", ROOT / "tests/simplest_bridge.cpp")
    if args.simplest in ("absence", "hot"):
        tests.append(("simplest_absence", ROOT / "tests/simplest_absence.cpp"))
    if args.simplest == "hot":
        tests.append(("simplest_hot", ROOT / "tests/simplest_hot.cpp"))
    if args.simplest == "project":
        tests.append(("project_selection", ROOT / "tests/simplest_project_selection.cpp"))
        tests.append(("project_bridge", ROOT / "tests/simplest_project_bridge.cpp"))
    if args.terminal_reader:
        tests.append(("terminal_reader_gate", ROOT / "tests/terminal_reader_gate.cpp"))
        tests.append(("independent_release", ROOT / "tests/independent_release.cpp"))
    if args.guarded_idle:
        tests.append(("idle_completion", ROOT / "tests/idle_completion.cpp"))
        tests.append(("guarded_idle", ROOT / "tests/guarded_idle.cpp"))
    for label, test in tests:
        binary = output / (label + "-test")
        test_common = [part for part in common if part not in ("-DAEHL_LEASED_MATCH=1", "-DAEHL_SNAPSHOT_MATCH=1", "-DAEHL_TERMINAL_READER=1", "-DAEHL_GUARDED_IDLE=1")]
        if label=="guarded_idle":
            test_common += ["-DAEHL_LEASED_MATCH=1","-DAEHL_SNAPSHOT_MATCH=1","-DAEHL_TERMINAL_READER=1","-DAEHL_GUARDED_IDLE=1"]
        if label in ("backend", "request", "guarded_idle"):
            # Fake SDK adapters do not establish authenticated resident admission.
            # Resource-only marker/witness controls are exercised separately.
            test_common = [part for part in test_common if part != "-DAEHL_RESOURCE_ONLY_MARKER=1"]
            # The actual SDK adapter calls only our fake callbacks here. Its separate
            # test configuration cannot activate the signed observer or its journal.
            test_config = output / (label + "-test-config"); test_config.mkdir(mode=0o700)
            test_text = (output / "CalibrationConfig.hpp").read_text().replace(
                "static constexpr const char* calibration_control", "static const char* calibration_control")
            if label == "request":
                for field in ("calibration_module", "calibration_executable"):
                    test_text = test_text.replace("static constexpr const char* " + field,
                                                  "static const char* " + field)
            (test_config / "CalibrationConfig.hpp").write_text(test_text)
            (test_config / "CalibrationConfig.hpp").chmod(0o600)
            test_common = [part if part != "-I" + str(output) else "-I" + str(test_config) for part in test_common]
            if label=="guarded_idle":
                test_common += ["-I"+str(output)] # Snapshot config, after isolated CalibrationConfig.
            if label == "request":
                test_common = test_common + ["-DAEHL_CALIBRATION_DIAGNOSTIC_CLOCK_TEST=1"]
        command = test_common + ["-fsanitize=address,undefined", "-fno-omit-frame-pointer", str(test)]
        if label in ("backend", "bridge") and args.reference_queue:
            command.append("-DAEHL_REFERENCE_QUEUE=1")
            if args.simplest:
                command.append("-DAEHL_SIMPLEST=1")
                if not native:
                    command.append("-DAEHL_SIMPLEST_BRIDGE=1")
        if label == "generic_class_matrix":
            command += ["-DAEHL_GENERIC_SLOTSET=1", "-DAEHL_GENERIC_UNIVERSAL=1", "-DAEHL_REFERENCE_QUEUE=1", "-DAEHL_GENERIC_BRIDGE=1"]
        if label == "generic_capture":
            command += ["-DAEHL_REFERENCE_QUEUE=1", "-fno-sanitize-recover=all"]
            if args.generic == "universal":
                command.append("-DAEHL_GENERIC_UNIVERSAL=1")
                if slotset:
                    command.append("-DAEHL_GENERIC_SLOTSET=1")
        if args.pick_render and label in ("generic_capture", "generic_class_matrix"):
            command.append("-DAEHL_CLASS_CATALOG=1")
        if label == "rsmb_refusal" or (label == "bridge" and args.compatibility == "pipl"):
            command += ["-DAEHL_PIPL_BRIDGE=1", "-I" + str(ROOT / "agent/native"), "-fno-sanitize-recover=all"]
        if label == "simplest_bridge":
            command += ["-DAEHL_BUILD_ID=" + cpp(build), "-fno-sanitize-recover=all"]
        if label == "adapter":
            if args.reference_queue:
                command.append("-DAEHL_REFERENCE_QUEUE=1")
            command += [str(Path(__file__).with_name("MarkerEffect.cpp"))]
        run(*(command + ["-o", str(binary)]))
        marker_binary = output / (marker + ".plugin") / "Contents/MacOS" / marker
        if label == "generic_capture":
            if args.runtime_slot:
                slot["generic_capture_sha256"] = sha(binary)
                results[label] = "PENDING"
            else:
                results[label] = check_generic(generic, args.generic_bundle, candidate, binary, marker_binary)
            continue
        if label in ("backend", "request", "guarded_idle"):
            test_control = output / (label + "-test-control"); test_control.mkdir(mode=0o700)
            test_args = [str(test_control)]
        elif label == "generic_class_matrix":
            test_args = [str(output / b["bundle"]["bundle"] / "Contents/MacOS" / Path(b["module"]).name)
                         for b in slot["slotset"]]
        elif label == "rsmb_refusal":
            test_args = [config["calibration_guest_module"]]
        elif label == "gain":
            test_args = [str(marker_binary), args.skeleton, str(sample_binary)]
        elif label == "simplest_bridge":
            simplest.verify_bundle(sample_bundle)
            test_args = [str(marker_binary), str(sample_binary)]
        elif label == "project_bridge":
            test_args = [str(marker_binary), build, config["calibration_marker_sha256"]]
        elif label in ("simplest_hot", "project_selection"):
            test_args = [str(sample_bundle)]
        elif label == "bridge":
            test_args = [str(marker_binary), config["calibration_guest_module"], build]
            if args.compatibility == "pipl":
                test_args += ["pipl", config["calibration_guest_build"]]
        elif label in ("simplest_absence", "frame", "recorded_match", "terminal_reader_gate", "independent_release", "idle_completion"):
            test_args = []
        else:
            test_args = [str(observer_module), token] if label == "inert" else [str(marker_binary), build, "AEHL Marker " + run_id[:12], match]
        results[label] = run(str(binary), *test_args)
        if label == "bridge" and args.compatibility == "pipl":
            results["pipl_preloaded"] = run(str(binary), *test_args, "preloaded")
        if label == "simplest_bridge":
            simplest.compare(results[label].encode("ascii"), build, native_frames)
            simplest.verify_bundle(sample_bundle)
            results["simplest_release"] = run(str(binary), *test_args, "--fail-setup-release")
        if label in ("bridge", "gain"):
            log = output / (label + "-frames.log")
            log.write_text(results[label])
            verifier = "gain_oracle.py" if label == "gain" else "marker_bridge_oracle.py"
            extra = [str(seed)] if args.compatibility == "pipl" else []
            results[label + "_oracle"] = run(sys.executable, "-IBS", str(ROOT / "tests" / verifier), str(log), *extra)
        if label == "adapter":
            oracle = load("calibration_artifact_oracle", Path(__file__).with_name("oracle.py"))
            results.update(oracle.check_adapter(results[label], seed))
    if args.leased_match:
        lease_folder = Path(run("python3", str(ROOT / "experiments/module_lease/collect.py")).strip())
        results["leased_provider"] = json.loads((lease_folder / "manifest.json").read_text())
    if args.snapshot_match:
        results["snapshot_decoder"] = run("python3", "-m", "unittest", "discover", "-s", "tests",
                                           "-p", "test_match_snapshot_receipt.py")
        control_binary = output / "snapshot-self-test"
        run("clang++", "-std=c++17", "-arch", "arm64", "-Wall", "-Wextra", "-Werror",
            "-fsanitize=address,undefined", str(ROOT / "tests/match_snapshot_self.cpp"),
            "-o", str(control_binary))
        results["snapshot_self_copy"] = run(str(control_binary))
        context_binary = output / "snapshot-context-test"
        run("clang++", "-std=c++17", "-arch", "arm64", "-Wall", "-Wextra", "-Werror",
            "-fsanitize=address,undefined", str(ROOT / "tests/match_snapshot_context.cpp"),
            "-o", str(context_binary))
        results["snapshot_context"] = run(str(context_binary))
        selection_binary = output / "snapshot-selection-test"
        run("clang++", "-std=c++17", "-arch", "arm64", "-Wall", "-Wextra", "-Werror",
            "-fsanitize=address,undefined", str(ROOT / "tests/match_selection.cpp"), "-o", str(selection_binary))
        results["snapshot_selection"] = run(str(selection_binary))
        region_binary = output / "snapshot-region-test"
        run("clang++", "-std=c++17", "-arch", "arm64", "-Wall", "-Wextra", "-Werror",
            "-fsanitize=address,undefined", str(ROOT / "tests/match_snapshot_region.cpp"),
            "-o", str(region_binary))
        results["snapshot_region"] = run(str(region_binary))
    if list(control.iterdir()):
        raise RuntimeError("inert test unexpectedly touched control journal")
    if checks.source_identity(ROOT, args.expected_commit) != source or sdk_files(sdk) != pins:
        raise RuntimeError("source/SDK changed during build")
    record = {"schema": "AEHL-STARTUP-CALIBRATION-1", "recorded_match": True, "leased_match": args.leased_match, "snapshot_match": args.snapshot_match, "selected_match": args.snapshot_match, "terminal_reader": args.terminal_reader, "guarded_idle": args.guarded_idle, "terminal_reader_runtime": "NOT_ADMITTED" if args.terminal_reader else "NOT_APPLICABLE", "snapshot_manifest": snapshot_record, "trace_identity": args.trace_identity, "source": source, "build_id": build,
              "registration_route_discriminator": args.discriminate_registration_route, "resource_match_name": resource_match,
              "resource_only_marker": args.resource_only_marker,
              "sdk_files": pins, "compiler": run("clang++", "--version"), "system_sdk": run("xcrun", "--show-sdk-version"),
              "run_id": run_id, "match_name": match, "seed": seed, "token": token, "config": config,
              "bundles": bundles, "offline_tests": results, "resource_pipl_identity": resource_proof,
              "observer_host_binding": "PROSPECTIVE_ONLY_NOT_AUTHORIZATION" if args.prospective_host else "UNCONFIGURED_INERT",
              "install": "NOT RUN", "AE_load": "NOT RUN", "AE_render": "NOT RUN", "late_registration": "NOT RUN",
              "scope": "offline diagnostic preparation; not a release or live approval"}
    if args.compatibility:
        record["compatibility"] = args.compatibility
        if args.native_motion:
            record["motion_guest"] = motion_guest
            if args.scene:
                record["scene_profile"] = args.scene
        if args.compatibility == "rsmb":
            record["rsmb_guest"] = live.RSMB_GUEST
    if marker_bridge:
        record["bridge_marker"] = guest
    if args.reference_queue:
        record["reference_queue"] = True
        record["explicit_terminal"] = True
        record["marker_version"] = 557057 if args.skeleton == "native" else 0x8001
    if args.skeleton:
        record.update(skeleton=args.skeleton, skeleton_receipt_sha256=sample.RECEIPT,
                      skeleton_guest=dict(bundle=sample.BUNDLE, files=sample.FILES))
        sample.verify_skeleton(record, output)
    if args.simplest:
        record.update(simplest=args.simplest, simplest_receipt_sha256=simplest.RECEIPT,
                      simplest_guest=dict(bundle=simplest.BUNDLE, files=simplest.FILES),
                      marker_version=simplest.VERSION if native else 0x8001)
        if args.simplest in ("absence", "hot"):
            # Keep the offline test copy outside the target. Pin a fresh, empty directory.
            simplest.verify_bundle(sample_bundle)
            sample_bundle.parent.rename(output / "offline-only")
            sample_bundle.parent.mkdir(mode=0o700)
            record["simplest_directory"] = simplest.empty_directory(sample_bundle.parent)
        if args.simplest == "hot":
            record["simplest_source"] = simplest.hot_identity(output / "offline-only" / simplest.BUNDLE)
        if args.simplest == "project":
            record["simplest_source"] = simplest.bundle_identity(sample_bundle)
        simplest.verify_simplest(record, output)
    if args.generic:
        record.update(slot)
        if args.pick_render:
            record["pick_render"] = True
        if args.isolate_glow:
            record["isolated_glow"] = True
        if paired:
            pair_kit.verify_pair(record, output)
        elif slotset:
            generic.verify_slotset(record, output)
        else:
            generic.verify(record, output)
    if args.native_motion:
        if paired:
            record.update(scene_pair=True, second_guest=second_guest)
            record = pair_kit.prepare_pair(record, output)
        live.verify_native_motion(record, output)
    if args.compatibility == "rsmb":
        live.verify_rsmb(record, output)
    elif args.compatibility == "pipl":
        live.verify_guest(record, output)
    if args.reuse_native_baselines:
        baseline = load("native_baseline", Path(__file__).with_name("native_baseline.py"))
        reference = load("baseline_reference", Path(__file__).with_name("reference.py"))
        record["native_baselines"] = baseline.reproduce(record, reference, sdk)
        if checks.source_identity(ROOT, args.expected_commit) != source or sdk_files(sdk) != pins:
            raise RuntimeError("source/SDK changed during native reproduction")
    manifest = output / "manifest.json"
    payload = (json.dumps(record, indent=2) + "\n").encode()
    if len(payload) > 24 * 1024 * 1024:
        raise ValueError("manifest exceeds the launcher's 24 MiB read limit")
    manifest.write_bytes(payload)
    manifest.chmod(0o600)
    if args.reference_queue:
        launcher = load("reference_launcher", Path(__file__).with_name("reference_launch.py"))
        launcher.package(output, record, sha(manifest))
    print(output)
    print("manifest_sha256=" + sha(manifest))


if __name__ == "__main__":
    main()
