"""Version-bound GBVM text-record relocation for localized ROMs.

Instruction layouts follow GBVM include/vm.i (verified against this game's
LOAD_TEXT 0 and DISPLAY_TEXT records). Only these records are replaced, not
game event commands. Original continuation addresses are retained.
"""
HELPERS = r'''
BANK = 0x4000
relocated = {}
direct_ascii = {}
free_text = []
for bank in range(107 + (len(groups)+3)//4, len(d)//BANK):
    if bank in (118,119,120,121,122,123):
        continue
    start = bank*BANK
    if d[start:start+BANK] == b'\xff' * BANK:
        free_text.append([start,start+BANK])


def save_far_text(a, old, payload, i):
    start = a-2
    display = a+len(old)+1
    span = display-start
    if span < 6 or start//BANK != display//BANK or start < BANK:
        raise ValueError(("overflow record cannot safely relocate",i,span,len(payload)))
    if d[start:a] != b'\x40\0' or d[a+len(old):display+1] != b'\0\x41':
        raise ValueError(("unexpected original VM text record",i))
    if b'\0' in payload or len(payload) > 255:
        raise ValueError(("invalid relocated text buffer",i,len(payload)))
    stub = b'\x40\0' + payload + b'\0\x0b\0'
    for slot in free_text:
        pos, end = slot
        if pos+len(stub) <= end:
            break
    else:
        raise ValueError(("insufficient unused ROM banks",i))
    slot[0] += len(stub)
    bank = pos//BANK
    ptr = (pos%BANK)+BANK
    return_ptr = (display%BANK)+BANK
    far = b'\x0a'+ptr.to_bytes(2,'big')+bytes([bank])
    # Six-byte records can fall through after VM_POP 0 (no stack mutation).
    call_and_jump = far + (b'\x02\0' if span == 6 else b'\x09'+return_ptr.to_bytes(2,'big'))
    assert d[pos:pos+len(stub)] == b'\xff'*len(stub)
    d[start:display] = call_and_jump + b'\0'*(span-len(call_and_jump))
    d[pos:pos+len(stub)] = stub
    relocated[a] = (pos,display,len(payload))
'''


def inject(source: str, checks: str) -> tuple[str,str]:
    # The packed string remains the same, except private long records may call a bounded text stub.
    prefix = "for a, s, v, txt, fid, i in todo:"
    if source.count(prefix) != 1:
        raise ValueError("Expected one original text-writing loop.")
    source = source.replace(prefix,HELPERS+'\n'+prefix)
    old = "        raise ValueError(('menu overflow', i, txt))"
    if source.count(old) != 1:
        raise ValueError("Expected original length check.")
    source = source.replace(old,"""        special = ''.join(_width_variants.get(c,(c,0))[0] for c in txt) if '_width_variants' in globals() else txt
        if not v and len(s)<4 and 0<len(special)<=len(s) and special.isascii() and special.isprintable():
            # These very short unformatted literals already use the base ASCII font.
            assert d[a-2:a] == b'\\x40\\0' and d[a+len(s):a+len(s)+2] == b'\\0\\x41'
            direct_ascii[a] = special.encode('ascii') + bytes([9])*(len(s)-len(special))
            d[a:a+len(s)] = direct_ascii[a]
        else:
            save_far_text(a, s, b, i)
        continue""")
    old = "len(val) + len(lines) - 1 + bool(v) * len(lines) > available or "
    if source.count(old) != 1:
        raise ValueError("Expected one original dialogue length check.")
    source = source.replace(old,'')
    asserted = '    got = d[a:a+len(s)]'
    checks = checks.replace(asserted,'''    if a in direct_ascii:
        assert d[a:a+len(s)] == direct_ascii[a] and d[a+len(s)+1] == 0x41
        continue
    if a in relocated:
        pos,display,size = relocated[a]
        call = d[a-2:a+5]
        assert call[0] == 0x0a and d[display:display+3] == orig[display:display+3] and d[display] == 0x41
        assert (call[3]-1)*BANK + int.from_bytes(call[1:3],'big') == pos
        if display-(a-2) == 6:
            assert call[4:6] == bytes([2,0])
        else:
            assert call[4] == 0x09 and int.from_bytes(call[5:7],'big') == BANK+display%BANK
        assert d[pos:pos+2] == b'\\x40\\0' and d[pos+2+size:pos+5+size] == b'\\0\\x0b\\0'
        got = d[pos+2:pos+2+size]
    else:
        got = d[a:a+len(s)]''')
    checks = checks.replace("verified_art = 0", """verified_art = 0
occupied = sorted((pos,pos+size+5) for pos,display,size in relocated.values())
for start,stop in occupied:
    assert 107 <= start//BANK <= 127 and start//BANK == (stop-1)//BANK
    assert orig[start:stop] == b'\\xff'*(stop-start)
assert all(left[1] <= right[0] for left,right in zip(occupied,occupied[1:]))
""")
    checks = checks.replace('"target_sha256":', '"relocated_records":len(relocated),"target_sha256":')
    return source,checks
