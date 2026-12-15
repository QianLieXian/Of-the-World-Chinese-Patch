from PIL import Image, ImageDraw
import re

d = open("of-the-world.gbc", "rb").read()


def ptr(i):
    return (d[i] - 1) * 16384 + int.from_bytes(d[i + 1 : i + 3], "little")


A = []
for m in re.finditer(
    rb"(?=([\x14-\x60][\x12-\x60][\x01-\x7f].[\x40-\x7f](?:\0\0\0|[\x01-\x7f].[\x40-\x7f])[\x01-\x7f].[\x40-\x7f][\x01-\x7f].[\x40-\x7f]))",
    d,
    re.S,
):
    i = m.start()
    w, h = d[i : i + 2]
    a, b, c, e = [ptr(i + j) for j in (2, 5, 8, 11)]
    if (
        not 0 < int.from_bytes(d[a : a + 2], "little") <= 256
        or max(d[e : e + w * h]) > 15
    ):
        continue
    A.append((i, w, h, a, b, c, e))
print(len(A))
import json

json.dump(A, open("maps.json", "w"))
for j, (i, w, h, a, b, c, e) in enumerate(A):
    im = Image.new("L", (w * 8, h * 8))
    for n, t in enumerate(d[c : c + w * h]):
        if t >= 192:
            t -= 256 - int.from_bytes(d[a : a + 2], "little")
        o = (b if d[e + n] & 8 else a) + 2 + t * 16
        tile = Image.new("L", (8, 8))
        tile.putdata(
            [
                255 - 85 * ((d[o + y] >> x & 1) + 2 * (d[o + y + 1] >> x & 1))
                for y in range(0, 16, 2)
                for x in range(7, -1, -1)
            ]
        )
        im.paste(tile, (n % w * 8, n // w * 8))
    im.save(f"m{j}.png")
