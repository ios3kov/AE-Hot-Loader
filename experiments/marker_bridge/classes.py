"""Build exact macOS effect classes without loading plug-in code."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess

HERE = Path(__file__).resolve().parent
LIMIT = 8192
_LEGACY = ((0x06400013, 0x08BA1489), (0x06400013, 0x08B01489), (0x02008254, 0x08F0148F))
_ALIAS = (0x06400013, 0x08B21489)
_WORD = r'(0x[0-9a-fA-F]{8})'
_RULE = re.compile(r'AEHL_CLASS_(RULE|DENY)\(([A-Z][A-Z0-9_]*),\s*' + r',\s*'.join([_WORD] * 4) + r'\)')


def _rules(path):
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError('invalid class rules path')
    result = []
    for index, line in enumerate(path.read_text(encoding='ascii').splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('//'):
            continue
        match = _RULE.fullmatch(line)
        if not match:
            raise ValueError(f'invalid class rule at line {index}')
        kind, code, *values = match.groups()
        m1, v1, m2, v2 = (int(v, 16) for v in values)
        if not (m1 or m2) or v1 & ~m1 or v2 & ~m2:
            raise ValueError(f'invalid mask in class rule {index}')
        result.append((kind, code, m1, v1, m2, v2))
    if not result:
        raise ValueError('empty class policy')
    return tuple(result)


RULES = _rules(HERE / 'GenericClassRules.def')


def rejection(flags, flags2):
    """Return the first unsupported SDK requirement, as in the native observer."""
    if any(type(word) is not int or not 0 <= word < 2**32 for word in (flags, flags2)):
        return 'INVALID_FLAGS'
    for kind, code, m1, v1, m2, v2 in RULES:
        if ((flags & m1) == v1 and (flags2 & m2) == v2) == (kind == 'DENY'):
            return code
    return None


def pairs(rows):
    if type(rows) is not list or not len(_LEGACY) <= len(rows) <= LIMIT:
        raise ValueError(f'expected 3..{LIMIT} class pairs')
    checked = []
    for row in rows:
        if type(row) is not list or len(row) != 2:
            raise ValueError('expected [flags, flags2] without names or paths')
        code = rejection(*row)
        if code:
            raise ValueError(reason(*row, code))
        checked.append(tuple(row))
    if tuple(checked[:3]) != _LEGACY or _ALIAS in checked or len(set(checked)) != len(checked):
        raise ValueError('ambiguous slot or changed base classes')
    if checked[3:] != sorted(checked[3:]):
        raise ValueError('additional classes must be sorted')
    return tuple(checked)


def _read(path):
    path = Path(path).absolute()
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError('invalid class catalog path')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > 512 * 1024:
            raise ValueError('invalid class catalog')
        raw = stream.read(info.st_size + 1)
        end = os.fstat(stream.fileno())
        if (len(raw) != info.st_size or info.st_mtime_ns != end.st_mtime_ns or
                info.st_ctime_ns != end.st_ctime_ns or not os.path.samestat(info, path.lstat())):
            raise ValueError('class catalog changed')
    return pairs(json.loads(raw.decode('ascii')))


def load_catalog(path=None):
    default = _read(HERE / 'GenericClassDefaults.json')
    extra = _read(path) if path is not None else ()
    combined = set(default).union(extra).difference(_LEGACY)
    rows = [list(pair) for pair in (*_LEGACY, *sorted(combined))]
    pairs(rows)
    return rows


def _bundles(roots, recursive):
    found = set()
    for folder in roots:
        root = Path(folder).absolute()
        if root.resolve(strict=True) != root or not root.is_dir() or root.suffix == '.plugin':
            raise ValueError('expected a canonical directory containing .plugin bundles')
        def fail(exc):
            raise exc
        for current, dirs, _ in os.walk(root, onerror=fail):
            for name in dirs:
                if name.endswith('.plugin'):
                    found.add(Path(current) / name)
                    if len(found) > LIMIT:
                        raise ValueError('too many candidate bundles')
            dirs[:] = [name for name in dirs if not name.startswith('.') and not name.endswith('.plugin')] if recursive else []
    return sorted(found)


MESSAGES = {
    'INVALID_FLAGS': 'Ожидаются два целых 32-битных слова PiPL',
    'CLASS_NOT_INSTALLED': 'В этой сборке нет слота для такой пары флагов',
    'RESERVED_BITS': 'PiPL использует зарезервированные биты SDK',
    'AUDIO_EFFECT': 'Профиль аудиоэффекта не поддерживает эту видеосцену',
    'NO_RENDER': 'Эффект не выполняет рендер',
    'OBSOLETE': 'Разработчик пометил эффект как устаревший',
    'PIPL_OVERRIDE': 'PiPL заменяет флаги, которые эффект возвращает при загрузке',
    'TRANSIENT_OUTPUT': 'В PiPL записаны временные флаги вызова',
    'AUTOMATIC_WITHOUT_WIDE': 'Автоматическая зависимость от времени требует Wide Time Input',
    'GUID_WITHOUT_SMART': 'Зависимости GUID требуют Smart Render',
    'ASYNC_WITHOUT_UI': 'Асинхронное обновление требует собственного интерфейса',
    'MFR_WITHOUT_FLATTEN': 'Для многокадрового рендера не хватает сериализации данных',
    'MUTABLE_WITHOUT_MFR': 'Изменяемые данные требуют многокадрового рендера',
    'FLOAT_WITHOUT_SMART': 'Для вещественных пикселей требуется Smart Render',
    'GPU_WITHOUT_SMART': 'Рендер на GPU требует Smart Render',
    'GPU_WITHOUT_FLOAT': 'Рендер на GPU требует поддержки вещественных пикселей',
    'DIRECTX_WITHOUT_GPU': 'DirectX требует поддержки GPU',
}


def reason(flags, flags2, code):
    message = MESSAGES.get(code, 'Неподдерживаемое сочетание требований SDK')
    words = '' if code == 'INVALID_FLAGS' else f' [0x{flags:08x}/0x{flags2:08x}]'
    return f'{code} {message}{words}'


def inventory(roots, recursive, selection):
    accepted, rejected, contracts = [], [], set(map(tuple, load_catalog()))
    for path in _bundles(roots, recursive):
        row = dict(bundle=str(path))
        try:
            guest = selection(path, path.parent)
            pair = guest['flags'], guest['flags2']
            row.update(flags=pair[0], flags2=pair[1], match=guest['match'], sha256=guest['sha256'])
            code = rejection(*pair)
            if code:
                rejected.append(dict(row, reason=code, detail=reason(*pair, code)))
            else:
                if pair != _ALIAS:
                    contracts.add(pair)
                accepted.append(row)
        except subprocess.CalledProcessError as exc:
            code = 'SIGNATURE_INVALID' if exc.cmd[0] == '/usr/bin/codesign' else 'INSPECTION_FAILED'
            rejected.append(dict(row, reason=code))
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            rejected.append(dict(row, reason='UNSUPPORTED_BUNDLE', detail=str(exc)))
    ordered = (*_LEGACY, *sorted(contracts.difference(_LEGACY)))
    return dict(class_catalog=[list(pair) for pair in ordered], accepted=accepted, rejected=rejected)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directories', type=Path, nargs='+')
    parser.add_argument('--recursive', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('catalog_generic', HERE / 'generic.py')
    generic = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generic)
    try:
        report = inventory(args.directories, args.recursive, generic.selection)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        pairs(report['class_catalog'])
        with args.output.open('x', encoding='ascii') as output:
            output.write(json.dumps(report['class_catalog']) + '\n')
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
