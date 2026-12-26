"""One-bank fallback for translated artwork that needs extra unique tiles.

The allowed original maps have one VRAM tileset and no bank-1 attributes.
The GBC's existing second tileset pointer is used without changing logic.
"""
HELPERS = r'''
_spill = {}
_spill_eligible = {52, 58, 59, 61, 112, 122, 126, 127, 128, 181, 195, 242}

def gfx_spill(n, addr, b, c, e, w, h, tile, js):
    if n not in _spill_eligible or b != -16384:
        raise ValueError(("tile overflow", n))
    if n not in _spill:
        assert not any(attr & 8 for attr in orig[e:e+w*h])
        assert d[addr+5:addr+8] == b'\0\0\0'
        assert all(k==n or max(e,other_e)>=min(e+w*h,other_e+ww*hh)
                   for k,(_,ww,hh,_,_,_,other_e) in enumerate(A))
        assert len(_spill)<12
        pos = 121*16384 + 4096*len(_spill)
        assert d[pos:pos+4096] == b'\xff'*4096
        d[addr+5:addr+8] = bytes([pos//16384]) + word(16384+pos%16384)
        _spill[n] = (pos,{})
    pos, pool = _spill[n]
    if tile not in pool:
        q = len(pool)
        assert q < 128
        pool[tile] = q
        d[pos:pos+2] = word(q+1)
        for y in range(8):
            for bit in range(2):
                put(pos+2+q*16+y*2+bit,
                    sum(((255-tile[y*8+x])//85 >> bit & 1) << (7-x) for x in range(8)))
    for j in js:
        put(c+j,pool[tile])
        put(e+j,orig[e+j] | 8)
'''

def inject(source: str) -> str:
    start = "for n, (addr, w, h, a, b, c, e) in enumerate(A):"
    if source.count(start) != 1:
        raise ValueError("Compiler background loop does not match.")
    source = source.replace(start, HELPERS+"\n"+start)
    expr = "                    raise ValueError(('tile overflow', n))"
    if source.count(expr) != 1:
        raise ValueError("Compiler bank-selection form does not match.")
    return source.replace(expr, "                    gfx_spill(n,addr,b,c,e,w,h,u,js)\n                    continue")
