"""Strict decoder for one owned arm64 public Match call. No AE operations."""
import re


def require(okay, reason):
    if not okay:
        raise ValueError(reason)


def fields(raw, schema, expected):
    require(isinstance(raw, bytes) and 0 < len(raw) <= 4096 and raw.endswith(b'\n'), 'record bounds')
    lines = raw.decode('ascii', 'strict').splitlines()
    require(lines[0] == schema, 'record schema')
    out = {}
    for line in lines[1:]:
        key, separator, value = line.partition('=')
        require(separator and key not in out and key in expected, 'record fields')
        out[key] = value
    require(set(out) == set(expected), 'missing fields')
    return out


def integer(value, lower=0, upper=2**64-1):
    require(re.fullmatch(r'0|[1-9][0-9]*|-[1-9][0-9]*', value) is not None, 'integer encoding')
    result = int(value)
    require(lower <= result <= upper, 'integer bounds')
    return result


def hex_bytes(value, maximum):
    require(0 < len(value) <= maximum*2 and len(value) % 2 == 0 and
            re.fullmatch('[0-9a-f]+', value) is not None, 'hex bounds')
    return bytes.fromhex(value)


COMMON = {'build', 'pid', 'birth', 'episode', 'call', 'thread', 'suite', 'version',
          'key', 'table', 'key_origin', 'capacity', 'output'}


def verify(build, pid, birth, suite_table, raw_key, raw_begin, raw_end, raw_provider, lease=None, selection=None):
    key = fields(raw_key, 'AEHL-CAL-MATCH-KEY-1',
                 {'build','pid','birth','table','input','key','error','monotonic_ms'})
    begin = fields(raw_begin, 'AEHL-CAL-MATCH-CALL-1', COMMON |
                   {'phase','function_hex','address','attribution','loaded_uuid','mapping_continuity','monotonic_ms'})
    end = fields(raw_end, 'AEHL-CAL-MATCH-CALL-1', COMMON |
                 {'phase','error','reentry','output_valid','match_hex','monotonic_ms'})
    provider = fields(raw_provider, 'AEHL-CAL-PROVIDER-1',
                      {'build','pid','birth','status','address','base','offset','path_hex','ownership'})
    for row in (key, begin, end, provider):
        require(row['build'] == build and integer(row['pid'],1,2**31-1) == pid and
                integer(row['birth'],1) == birth, 'process/run identity')
    require(all(begin[name] == end[name] for name in COMMON), 'call pairing')
    for row in (key, begin):
        require(integer(row['table'],1) == suite_table, 'suite identity')
    selected = integer(key['key'], -(2**31), 2**31-1)
    require(selected != 0 and (key['input'] == '0' if selection is None else integer(key['input'],0,2**31-1)>=0) and key['error'] == '0' and
            integer(begin['key'], -(2**31), 2**31-1) == selected, 'enumerated key')
    require(begin['suite'] == 'AEGP Effect Suite' and begin['version'] == '5' and
            begin['call'] == '1' and begin['key_origin'] == ('NameProjection_Observe_returned_Next' if selection is None else 'OwnMarker_Selected_Returned_Next'), 'call context')
    integer(begin['episode'],1); integer(begin['thread'],1); integer(begin['output'],1)
    # Exact SDK25.6_61 profile (AEGP_MAX_EFFECT_MATCH_NAME_SIZE), not caller input.
    capacity = integer(begin['capacity'],48,48)
    require(begin['phase'] == 'CALL_INTENT' and end['phase'] == 'RETURN' and
            end['error'] == '0' and end['reentry'] == 'NO' and end['output_valid'] == 'YES', 'call refusal')
    require(integer(key['monotonic_ms']) <= integer(begin['episode']) <= integer(begin['monotonic_ms']) <=
            integer(end['monotonic_ms']), 'event ordering')
    output = hex_bytes(end['match_hex'], capacity-1)
    require(b'\0' not in output, 'output terminator')
    # Public buffer is preserved as bytes, without assuming UTF-8 encoding.
    require(begin['attribution'] == 'DLADDR_METADATA_ONLY', 'attribution source')
    expected_uuid = 'a1e61d1111e031e580fc1a594c5d1f31' if lease else 'UNKNOWN'
    expected_continuity = 'MODULE_LEASE_NORMAL_LOADER' if lease else 'UNKNOWN'
    require(begin['loaded_uuid'] == expected_uuid and begin['mapping_continuity'] == expected_continuity,
            'attribution scope')
    representation = hex_bytes(begin['function_hex'],8)
    require(len(representation) == 8, 'unsupported pointer ABI')
    address = integer(begin['address'],1)
    require(int.from_bytes(representation,'little') == address, 'captured pointer differs')
    require(provider['status'] == 'IMAGE_DESCRIBED' and provider['ownership'] == 'NOT_ACQUIRED' and
            integer(provider['address'],1) == address, 'provider pointer')
    base, offset = integer(provider['base'],1), integer(provider['offset'])
    require(address >= base and address-base == offset, 'provider arithmetic')
    path = hex_bytes(provider['path_hex'],1023)
    require(path.startswith(b'/') and b'\0' not in path, 'provider path')
    if lease:
        verify_lease(build,pid,birth,lease,base,address,provider['path_hex'],begin,end)
    if selection is not None:
        verify_selection(selection[0],selection[1],key,begin,end)
    return {'status':'LEASED_LOCAL_MATCH_COMPLETED' if lease else 'RECORDED_LOCAL_MATCH_COMPLETED', 'key':selected,
            'function':address, 'provider_base':base, 'provider_offset':offset,
            'provider_path_hex':provider['path_hex'], 'match_hex':output.hex(),
            'scope':'owned caller receipt; callee entry not directly observed',
            'loaded_uuid':expected_uuid, 'mapping_continuity':expected_continuity,
            'downstream_reader_execution':'UNKNOWN', 'descriptor_lifetime':'UNKNOWN',
            'published_member_identity':'UNKNOWN'}


def verify_lease(build,pid,birth,raw,base,address,path,begin,end):
    common = {'build','pid','birth','base','uuid_hex','path_hex','phase','monotonic_ms'}
    start = fields(raw[0],'AEHL-CAL-LEASE-1',common |
                   {'anchor','flags','header_extent','exec_begin','exec_end'})
    finish = fields(raw[1],'AEHL-CAL-LEASE-1',common | {'close_error'})
    for row in (start,finish):
        require(row['build']==build and integer(row['pid'],1)==pid and integer(row['birth'],1)==birth,
                'lease process identity')
        require(integer(row['base'],1)==base and row['path_hex']==path and
                row['uuid_hex']=='a1e61d1111e031e580fc1a594c5d1f31','lease provider identity')
    require(start['phase']=='ACQUIRED' and finish['phase']=='RELEASED' and finish['close_error']=='0',
            'lease lifecycle')
    require(start['flags']=='NOLOAD_LAZY_LOCAL_FIRST' and start['header_extent']=='4920' and
            integer(start['anchor'],1)==base+0x7fcc,'lease anchor/flags')
    lower,upper=integer(start['exec_begin'],1),integer(start['exec_end'],1)
    require(lower==base and upper-base==737280 and lower<=address<upper,'leased executable range')
    require(integer(start['monotonic_ms'])<=integer(begin['monotonic_ms'])<=
            integer(end['monotonic_ms'])<=integer(finish['monotonic_ms']),'lease call enclosure')


def verify_selection(raw, expected_identity, key, begin, end):
    expected={'build','pid','birth','table','suite','version','acquisition','enumeration','complete','policy',
        'candidates','next_event','input','key','next_error','next_ms','discovery_call','discovery_error',
        'discovery_ms','identity_hex','expected_hex','captured_call','captured_episode','selection_ms','member_continuity'}
    row=fields(raw,'AEHL-CAL-SELECTION-1',expected)
    for name in ('build','pid','birth','table','key'):
        require(row[name]==key[name]==begin[name]==end[name],'selection context')
    require(row['suite']==begin['suite'] and row['version']==begin['version'] and
            row['captured_call']==begin['call'] and row['captured_episode']==begin['episode'],'selection call link')
    require(row['complete']=='YES' and row['policy']=='EXACT_RUN_MARKER_V1' and row['candidates']=='1' and
            row['next_error']==row['discovery_error']=='0' and row['member_continuity']=='UNKNOWN','selection scope')
    require(row['input']==key['input'] and row['next_ms']==key['monotonic_ms'],'selection Next link')
    require(integer(row['next_event'],1)<integer(row['discovery_call'],1),'selection event order')
    require(integer(row['acquisition'],1)<=integer(row['enumeration'],1)<=integer(row['next_ms'])<=
            integer(row['discovery_ms'])<=integer(row['captured_episode'])<=integer(row['selection_ms'])<=
            integer(begin['monotonic_ms']),'selection time order')
    require(isinstance(expected_identity,bytes) and 0<len(expected_identity)<48 and b'\0' not in expected_identity and
            hex_bytes(row['identity_hex'],47)==hex_bytes(row['expected_hex'],47)==expected_identity and
            hex_bytes(end['match_hex'],47)==expected_identity,'selection marker acceptance')
    selected=integer(row['key'],703,33469)
    # Pinned Match lane: 32-bit subtract702, then signed16, strictly positive without truncation.
    index=selected-702;require(1<=index<=32767,'selection positive-index lane')
    return {'status':'OWN_MARKER_KEY_SELECTED_AND_MATCHED','key':selected,'derived_index':index,
            'index_scope':'PINNED_BUILD_ANALYSIS_NOT_PUBLIC_KEY_ENCODING','member_continuity':'UNKNOWN'}
