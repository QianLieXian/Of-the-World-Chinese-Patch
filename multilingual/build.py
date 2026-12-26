#!/usr/bin/env python3
"""Build and verify an Of The World V1.6.6 language delta. Never packages a ROM."""

from __future__ import annotations

import argparse
import ast
import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
SOURCE = "d8445f1d8bae56300a263c2feaa7778dae49fe43c5732f4f820fb24ecc93c716"
WEB = "23bd14a66c7621ff409042fcee59556042c3cd5a7823dbcc886a2d4f1f31219d"
OFFSETS = (334, 335, 1114, 1115, 1116, 1117, 0x77F1B, 0x100AC3, 0x10AB02, 0x11F31B, 0x19281E)
VALUES = (25, 229, 251, 62, 165, 190, 98, 97, 97, 66, 66)
QA = """
import hashlib
for a, s, v, txt, fid, i in todo:
    prefix = s[:v - 2] if v else b''
    got = d[a:a+len(s)]
    assert got.startswith(prefix + bytes([2, fid])), ("prefix", i)
    inv = {v:k for k,v in maps[fid].items()}
    pos = len(prefix) + 2
    reconstructed = ''.join(chr(x) if x < 32 else inv[x] for x in got[pos:pos+len(txt)])
    assert reconstructed == txt, ("dialogue", i)
for fid, code in maps.items():
    entry = tb + (fid - 1) * 3
    bank, pointer = d[entry], int.from_bytes(d[entry+1:entry+3], 'little')
    off = (bank - 1) * 16384 + pointer
    for char, slot in code.items():
        lookup = d[off+8+slot]
        image = Image.new("1", (8, 8), 1)
        ImageDraw.Draw(image).text((0,0),char,font=font,fill=0)
        actual = d[off+264+lookup*16:off+280+lookup*16]
        expected = bytes(x for y in image.tobytes() for x in (y,y))
        assert actual == expected, ("glyph", fid, char)
assert len(d) == len(orig) == 2097152
assert sum(d[:334]+d[336:]) & 65535 == int.from_bytes(d[334:336], "big")
from pathlib import Path
from functools import lru_cache
def tile_ptr(j):
    return (d[j] - 1) * 16384 + int.from_bytes(d[j+1:j+3], "little")
@lru_cache(maxsize=65536)
def tile_read(f,q):
    offsets = 16*q+f+2
    return bytes(255-85*((d[offsets+y]>>x & 1) + 2*(d[offsets+y+1]>>x & 1))
                 for y in range(0,16,2) for x in range(7,-1,-1))
verified_art = 0
for n,(addr,w,h,a,b,c,e) in enumerate(A):
    path = Path(f"g{n}.png")
    if not path.exists(): continue
    expected = Image.open(path).convert("L")
    main,supp = tile_ptr(addr+2),tile_ptr(addr+5)
    for i in range(w*h):
        f = supp if d[e+i]&8 else main
        q = d[c+i]
        if q >= 192: q += int.from_bytes(d[f:f+2],"little")-256
        x,y = i%w*8,i//w*8
        assert tile_read(f,q) == expected.crop((x,y,x+8,y+8)).tobytes(), ("art readback",n,x,y)
    verified_art += 1
assert verified_art == cnt
import json
with open("qa.json", "w", encoding="utf8") as f:
    json.dump({"unique_dialogue":len(D),"ordinary_dialogue_occurrences":len(R),
               "extra_records":len(todo)-len(R),"extra_groups_scanned":len(seen),
               "font_banks":len(groups),"backgrounds":cnt,"art_readback":verified_art,"title_buttons":2,
               "target_sha256":hashlib.sha256(d).hexdigest()}, f)
"""


def digest(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def checked_rom(path: Path) -> bytes:
    source = path.read_bytes()
    if len(source) != 2097152:
        raise ValueError("Not a supported 2 MiB ROM.")
    if digest(source) == WEB:
        data = bytearray(source)
        for offset, value in zip(OFFSETS, VALUES, strict=True):
            data[offset] = value
        source = bytes(data)
    if digest(source) != SOURCE:
        raise ValueError("Original SHA-256 does not match either V1.6.6 build.")
    return source


def localize_compiler(ui: dict[str, str], font_style: str | None, long_text: bool, tile_banks: bool, wider_ending: bool) -> str:
    code = ast.parse((REPO / "src/compile_rom.py").read_text(encoding="utf8"))
    used = set()

    class Locale(ast.NodeTransformer):
        def visit_Constant(self, node: ast.Constant):
            if isinstance(node.value, str) and node.value in ui:
                used.add(node.value)
                return ast.copy_location(ast.Constant(ui[node.value]), node)
            return node

    code = Locale().visit(code)
    if used != set(ui):
        raise ValueError(f"Unused graphic or menu labels: {sorted(set(ui)-used)!r}")
    source, checks = ast.unparse(code), QA
    if font_style == "latin-vwf":
        from compact_latin import inject
        source, checks = inject(source, checks)
    else:
        old = "tile = Image.new('L', (width or len(t) * 8, 8), bg)"
        assert source.count(old) == 1
        source = source.replace(old, "assert width is None or len(t) * 8 <= width, ('art text overflow', n, t, width)\n        " + old)
    if tile_banks:
        assert source.count("if n in (57, 177):") == 2
        source = source.replace("if n in (57, 177):", "if n in (57, 59, 177):")
        old = "pos = (118 if n == 57 else 119) * 16384"
        assert source.count(old) == 1
        source = source.replace(old, "pos = {57:118, 59:120, 177:119}[n] * 16384\n            assert f == a and not any(v & 8 for v in orig[e:e+w*h])\n            assert not any(v >= 192 for v in orig[c:c+w*h])\n            assert d[pos:pos+16384] == b'\\xff' * 16384")
        from tile_spill import inject
        source = inject(source)
    if wider_ending:
        old = "im.getpixel((32, 48)), 24)"
        assert source.count(old) == 1
        source = source.replace(old, "im.getpixel((32, 48)), 40)")
    if long_text:
        from relocate_text import inject
        source, checks = inject(source, checks)
    return source + "\n" + checks


def build(rom: Path, font: Path, lang: str, out: Path, check: bool):
    table = json.loads((ROOT / "manifest.json").read_text(encoding="utf8"))
    version = next((m for m in table if m["id"] == lang and "font_sha256" in m), None)
    if version is None:
        raise ValueError("No buildable target with that identifier.")
    src = checked_rom(rom)
    font_blob = font.read_bytes()
    if digest(font_blob) != version["font_sha256"]:
        raise ValueError("Pixel-font hash mismatch. See multilingual/README.md.")
    lang_dir = ROOT / "locale" / lang
    ui = json.loads((lang_dir/"ui.json").read_text(encoding="utf8"))
    dialogue = (lang_dir/"dialogue.tsv").read_text(encoding="utf8")
    values = [line.split("\t", 1) for line in dialogue.splitlines()]
    if len(values) != 2318 or any(int(x) != i or not y for i,(x,y) in enumerate(values)):
        raise ValueError("Dialogue must contain exactly IDs 0–2317 in order, all nonempty.")
    from fontTools.ttLib import TTFont
    cmap = TTFont(font).getBestCmap()
    needed = {ch for _, txt in values for ch in txt if ord(ch) >= 32}
    needed |= {ch for txt in ui.values() for ch in txt if ord(ch) >= 32}
    missing = sorted(ch for ch in needed if ord(ch) not in cmap or cmap[ord(ch)] == ".notdef")
    if missing:
        raise ValueError(f"Font has no mapped glyph for {missing!r}")
    with tempfile.TemporaryDirectory(prefix="otw-build-") as name:
        tmp = Path(name)
        (tmp/"of-the-world.gbc").write_bytes(src)
        (tmp/"font.ttf").write_bytes(font_blob)
        (tmp/"zh.tsv").write_text(dialogue, encoding="utf8")
        (tmp/"compile_rom.py").write_text(localize_compiler(ui, version.get("font_style"), version.get("long_text",False), version.get("tile_banks",False), version.get("wider_ending",False)), encoding="utf8")
        for f in ("extract.py", "scan.py"):
            shutil.copyfile(REPO/"src"/f, tmp/f)
        for f in ("scan.py", "compile_rom.py"):
            subprocess.run([sys.executable,"-X","utf8",f], cwd=tmp, check=True)
        patched = (tmp/"of-the-world-zh.gbc").read_bytes()
        qa = json.loads((tmp/"qa.json").read_text(encoding="utf8"))
    difference = bytes(a ^ b for a,b in zip(src,patched,strict=True))
    delta = gzip.compress(difference, compresslevel=9, mtime=0)
    if check and (digest(patched) != version["sha256"] or
                  gzip.decompress((ROOT/"patches"/f"{lang}.gz").read_bytes()) != difference):
        raise ValueError("Build does not match packaged delta or expected result.")
    out.mkdir(parents=True, exist_ok=True)
    (out/f"{lang}.gz").write_bytes(delta)
    (out/f"{lang}-qa.json").write_text(json.dumps(qa,indent=2)+"\n",encoding="utf8")
    return qa


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom",type=Path)
    parser.add_argument("font",type=Path)
    parser.add_argument("language")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--check",action="store_true")
    a=parser.parse_args()
    print(json.dumps(build(a.rom,a.font,a.language,a.out,a.check),indent=2))
