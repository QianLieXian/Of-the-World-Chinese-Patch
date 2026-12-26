"""Optional narrow type for Latin locales on the original GB Studio text engine.

Font descriptor flags/raster semantics: chrismaltby/gbvm include/gbs_types.h,
src/core/ui.c. Widths are in pixels. We never move event records.
"""
from textwrap import dedent

HELPERS = r'''
from functools import lru_cache
from PIL import ImageChops

_width_variants = {}
_width_ids = {}


def align_complete_lines(text):
    # Finish on a tile edge so a completed line leaves no unpainted white block.
    # Widen only existing glyph background advance; no extra ROM bytes.
    import re
    parts = re.split(r"(\x03..|\n)",text,flags=re.S)
    for i,span in enumerate(parts):
        if not span or ord(span[0])<32:
            continue
        remaining = (-pixels(span)) % 8
        if not remaining: continue
        letters = list(span)
        order = sorted(range(len(letters)),key=lambda n:(letters[n]!=' ',-n))
        for n in order:
            original = letters[n]
            width = glyph(original)[1]
            increase = min(remaining,8-width)
            if not increase: continue
            wanted = (original,width+increase)
            new = _width_ids.setdefault(wanted,chr(0xE000+len(_width_ids)))
            _width_variants[new] = wanted
            letters[n] = new
            remaining -= increase
            if not remaining: break
        assert not remaining
        parts[i] = ''.join(letters)
    return ''.join(parts)

@lru_cache(maxsize=None)
def glyph(ch):
    if ch in _width_variants:
        base, proposed = _width_variants[ch]
        return glyph(base)[0], proposed
    im = Image.new('1', (8, 8), 1)
    ImageDraw.Draw(im).text((0,0), ch, font=font, fill=0)
    if ch == ' ':
        return im.tobytes(), 3
    inverted = ImageChops.invert(im.convert('L'))
    box = inverted.getbbox()
    if box is None:
        return im.tobytes(), 4
    left, top, right, bottom = box
    compact = Image.new('1', (8,8), 1)
    compact.paste(im.crop((left,0,right,8)),(0,0))
    return compact.tobytes(), min(8, right-left+1)


def pixels(text):
    return sum(glyph(c)[1] for c in text)


def ink_extent(text):
    if not text: return 0
    blob,width = glyph(text[-1])
    mask = ImageChops.invert(Image.frombytes('1',(8,8),blob).convert('L'))
    box = mask.getbbox()
    return pixels(text)-width+(box[2] if box else 0)


def draw_compact(image, text, fill, x=0):
    for ch in text:
        blob,width = glyph(ch)
        mask = ImageChops.invert(Image.frombytes('1',(8,8),blob).convert('L'))
        image.paste(fill,(x,0,x+8,8),mask)
        x += width


def compact_wrap(text, cols):
    limit = cols * 8
    lines = []
    while pixels(text) > limit:
        k = 0
        px = 0
        for k, ch in enumerate(text):
            px += glyph(ch)[1]
            if px > limit:
                break
        split = text.rfind(' ', 0, k + 1)
        if split < 1:
            split = k
        if not split:
            raise ValueError(('unbreakable text', text, limit))
        lines.append(text[:split].rstrip())
        text = text[split:].lstrip()
    return lines + [text]
'''

ORIG_HEADER = r"""data = bytearray(b'\x01\xff' + word(ptr + 8) + b'\x00\x00' + word(ptr + 264) + bytes(256))"""
VWF_HEADER = r"""data = bytearray(b'\x03\xff' + word(ptr + 8) + word(ptr + 264) + word(ptr + 264 + len(g)) + bytes(256 + len(g)))"""
ORIG_RASTER = """im = Image.new('1', (8, 8), 1)
        ImageDraw.Draw(im).text((0, 0), c, font=font, fill=0)
        if im.tobytes() == b'\\xff' * 8 and c != ' ':
            missing.add(c)
        for l in im.tobytes():"""
VWF_RASTER = """raster, width = glyph(c)
        data[264 + m] = width
        if raster == b'\\xff' * 8 and _width_variants.get(c,(c,0))[0] != ' ':
            missing.add(c)
        for l in raster:"""


def inject(src: str, qa: str) -> tuple[str, str]:
    def repl(old: str, new: str):
        nonlocal src
        if src.count(old) != 1:
            raise ValueError(f'Cannot identify original compiler section {old[:90]!r}')
        src = src.replace(old,new,1)

    repl("font = ImageFont.truetype(glob.glob('*.ttf')[0], 8)",
         "font = ImageFont.truetype(glob.glob('*.ttf')[0], 8)\n" + dedent(HELPERS))
    repl('lines = wrap(val, w)', 'lines = compact_wrap(val, w)')
    repl("    fid = place(txt.replace('\\n', ''))","    txt = align_complete_lines(txt)\n    fid = place(txt.replace('\\n', ''))")
    repl("    fid = place(''.join((c for c in val if ord(c) >= 32)))","    val = align_complete_lines(val)\n    fid = place(''.join((c for c in val if ord(c) >= 32)))")
    old_pad = "    if r % 2 and r >= 3:\n        b += bytes([3, 2, 2])\n        r -= 3\n    if r % 2:\n        b += b' '\n    b += b'\\x01\\x03' * (r // 2)"
    repl(old_pad, "    b += b'\\x09' * r")
    repl(ORIG_HEADER,VWF_HEADER)
    repl(ORIG_RASTER,VWF_RASTER)
    repl("tile = Image.new('L', (width or len(t) * 8, 8), bg)\n        ImageDraw.Draw(tile).text((0, 0), t, font=font, fill=fg)",
         "assert width is None or ink_extent(t) <= width, ('art text overflow', n, t, ink_extent(t), width)\n        tile = Image.new('L', (width or max(1,pixels(t)), 8), bg)\n        draw_compact(tile,t,fg)")
    repl("ImageDraw.Draw(pic).text((0, 0), label, font=font, fill=1)",
         "assert ink_extent(label) <= 32, ('title text overflow', label, ink_extent(label))\n    draw_compact(pic,label,1,(32-ink_extent(label))//2)")
    start = qa.index('        image = ')
    end = qa.index('        assert actual == expected',start)
    qa = qa[:start]+'''        glyph_addr = (bank - 1)*16384 + int.from_bytes(d[off+6:off+8], 'little')
        width_addr = (bank - 1)*16384 + int.from_bytes(d[off+4:off+6], 'little')
        blob, width = glyph(char)
        assert d[width_addr+lookup] == width, ("advance", char)
        actual = d[glyph_addr+lookup*16:glyph_addr+(lookup+1)*16]
        expected = bytes(x for y in blob for x in (y,y))
'''+qa[end:]
    return src,qa
