"""Strict lower-level four-byte journal adapter; no process/memory operations."""
import re

def require(value, reason):
    if not value:
        raise ValueError(reason)

def lower_reads(text, address):
    """A dump must immediately follow its matching lower read receipt.

    The full underlying journal and exact-file call path remain required evidence.
    This parses a receipt; it does not authenticate arbitrary supplied text.
    """
    lines = text.splitlines()
    result = []
    for i, line in enumerate(lines):
        m = re.search(r'MachTask::ReadMemory \( addr = (0x[0-9a-f]+), size = 4, buf = (0x[0-9a-f]+)\) => 4 bytes read$', line)
        if not m or int(m[1], 16) != address or i + 1 == len(lines):
            continue
        dump = re.search(r'(0x[0-9a-f]+):((?: [0-9a-f]{2}){4})\s*$', lines[i + 1])
        if dump and int(dump[1], 16) == address:
            result.append(dict(line=i+1, buffer=m[2], value=bytes.fromhex(dump[2]).hex()))
    return result

def installation(text, address, original):
    """Accept one intentional Z0 installation with distinct ordered raw values."""
    require(re.fullmatch('[0-9a-f]{8}', original) and original != '000020d4', 'original instruction')
    lines = text.splitlines()
    entries = [i for i, x in enumerate(lines) if
               re.search(r'CreateBreakpoint \( addr = 0x[0-9a-f]+, length = 4, hardware = 0\)', x) and
               int(re.search(r'addr = (0x[0-9a-f]+)', x)[1], 16) == address]
    require(entries, 'missing selected installation')
    # Loading can retire/recreate a location before the cooperative gate. Accept
    # only its latest complete raw original -> trap generation, not a global count.
    start = entries[-1]
    end = next((i for i in range(start+1, min(len(lines), start+64)) if
                'EnableBreakpoint (' in lines[i] and ' : SUCCESS.' in lines[i] and
                'addr = 0x%x ' % address in lines[i]), None)
    require(end is not None, 'missing selected installation completion')
    require(not any(('DisableBreakpoint (' in x or '::mach_vm_write (' in x) and
                    'addr = 0x%x' % address in x for x in lines[end+1:]), 'selected site changed after installation')
    segment = '\n'.join(lines[start:end+1])
    reads = lower_reads(segment, address)
    require([x['value'] for x in reads] == [original, '000020d4'], 'raw original/trap evidence')
    require(reads[0]['line'] < reads[1]['line'], 'read order')
    operations = {}
    operation_lines = []
    tasks = []
    for name in ['mach_vm_write', 'vm_machine_attribute']:
        rows = [x for x in segment.splitlines() if '::'+name+' (' in x and
                'addr = 0x%x,' % address in x]
        require(len(rows) == 1 and 'err = 0x00000000' in rows[0], name+' result')
        require(('dataCnt = 4' if name == 'mach_vm_write' else 'size = 4') in rows[0], name+' extent')
        if name == 'vm_machine_attribute':
            require('attr = MATTR_CACHE, mattr_value => MATTR_VAL_CACHE_FLUSH' in rows[0], 'cache operation')
        task = re.search(r'task = (0x[0-9a-f]+),', rows[0])
        require(task, 'operation task'); tasks.append(task[1])
        operation_lines.append(segment.splitlines().index(rows[0])+1)
        operations[name] = rows[0]
    require(tasks[0] == tasks[1], 'write/cache task mismatch')
    require(reads[0]['line'] < operation_lines[0] < operation_lines[1] < reads[1]['line'], 'operation order')
    return dict(status='RAW_SW_INSTALL_RECEIPT', raw_reads=reads, operations=operations,
                log_lines=[start+1, end+1],prior_installation_count=len(entries)-1)

def protection_cycle(text, address):
    """Selected exact four-byte transition, allowing observed COW fallback.

    A failed RW attempt is acceptable only when followed by successful RW|COPY,
    with a successful restoration to the recorded RX protection.
    """
    rows=[x for x in text.splitlines() if '::mach_vm_protect (' in x and
          'addr = 0x%x,' % address in x and 'size = 4,' in x]
    attempts=[]
    for row in rows:
        match=re.search(r'set_max = 0, prot = (\d+) \)',row)
        require(match,'protection request')
        status='ok' if 'err = 0x00000000' in row else 'failure'
        attempts.append((int(match[1]),status))
    require(attempts in [[(3,'ok'),(5,'ok')],[(3,'failure'),(19,'ok'),(5,'ok')]], 'selected VM protection cycle')
    return dict(rows=rows,attempts=attempts)

def restoration(text, address, original):
    """Completed selected removal in a post-capture journal; incomplete refuses."""
    lines = text.splitlines()
    label = 'MachProcess::DisableBreakpoint ( addr = 0x%x, remove = 1 )' % address
    starts = [i for i, line in enumerate(lines) if line.endswith(label)]
    require(len(starts) == 1, 'selected removal start')
    start = starts[0]
    end = next((i for i in range(start+1, len(lines)) if lines[i].endswith(label+' => success')), None)
    require(end is not None, 'selected removal incomplete')
    segment = '\n'.join(lines[start:end+1])
    reads = lower_reads(segment, address)
    require([row['value'] for row in reads] == ['000020d4', original], 'raw trap/original restoration')
    # Validate the operation footprint directly, retaining raw receipt order.
    ops = []
    for name, extent in [('mach_vm_write','dataCnt = 4'),('vm_machine_attribute','size = 4')]:
        rows = [(i+1,x) for i,x in enumerate(segment.splitlines()) if '::'+name+' (' in x and 'addr = 0x%x,' % address in x]
        require(len(rows)==1 and extent in rows[0][1] and 'err = 0x00000000' in rows[0][1],name+' restoration')
        ops.append(rows[0])
    require('attr = MATTR_CACHE, mattr_value => MATTR_VAL_CACHE_FLUSH' in ops[1][1], 'restore cache type')
    require(re.search(r'task = (0x[0-9a-f]+)',ops[0][1])[1] == re.search(r'task = (0x[0-9a-f]+)',ops[1][1])[1], 'restore task mismatch')
    require(reads[0]['line'] < ops[0][0] < ops[1][0] < reads[1]['line'], 'restoration order')
    require(not any(('::mach_vm_write (' in x or 'CreateBreakpoint (' in x) and 'addr = 0x%x' % address in x for x in lines[end+1:]), 'site changed after restoration')
    return dict(status='RAW_SW_RESTORATION_RECEIPT',log_lines=[start+1,end+1],raw_reads=reads,operations=ops,protection=protection_cycle(segment,address))
