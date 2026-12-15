from extract import d, D, R
import re
import glob, struct
from PIL import Image, ImageDraw, ImageFont

font = ImageFont.truetype(glob.glob("*.ttf")[0], 8)
Z = {
    int(key): value
    for key, value in (
        line.split("\t", 1)
        for line in open("zh.tsv", encoding="utf8").read().splitlines()
    )
}
assert len(Z) == len(D) == 2318 and set(Z) == set(range(len(D)))


def wrap(s, w):
    lines = []
    while len(s) > w:
        i = w
        if len(s) <= 2 * w:
            mid = (len(s) + 1) // 2
            i = min(
                range(max(4, len(s) - w), w + 1),
                key=lambda x: (
                    abs(x - mid)
                    - (5 if s[x - 1] in "，。！？、：" else 0)
                    + (20 if s[x] in "，。？！、）…」：" or s[x - 1] in "（「" else 0)
                ),
            )
        while i > 3 and s[i] in "，。？！、）…」：":
            i -= 1
        lines.append(s[:i])
        s = s[i:]
    return lines + [s]


T = []
for a, s, v, k in R:
    i = D[k]
    if i not in Z:
        continue
    val = Z[i]
    w = 15 if v else 18
    lines = wrap(val, w)
    available = len(s) - v - (0 if v else 2)
    if (
        len(val) + len(lines) - 1 + bool(v) * len(lines) > available
        or len(lines) > s[v:].count(10) + 1
    ):
        raise ValueError(("text overflow", i, val))
    T.append((a, s, v, lines, i))


groups = []


def place(chars):
    chars = set(chars) | {" "}
    best = max(
        (g for g in groups if len(g | chars) <= 224),
        key=lambda g: len(g & chars),
        default=None,
    )
    if best is None:
        best = set()
        groups.append(best)
    best.update(chars)
    return groups.index(best) + 6


todo = []
for a, s, v, lines, i in sorted(T, key=lambda x: -len(set("".join(x[3])))):
    txt = ("\n " if v else "\n").join(lines)
    if v:
        txt = " " + txt
    fid = place(txt.replace("\n", ""))
    todo.append((a, s, v, txt, fid, i))

# extra
extras = """是|否
玩法|狼女孩|网游偶遇|王子的意见|工作|音乐|新作|消失吧
接纳力量|拒绝力量
虚空五钥匙|虚空离家后|好结局名单|森林小游戏
是|否
制作：Temmie Chang
故事与美术|Temmie Chang
音乐|John "Joy" Tay|Easynam
住民旋律|Camellia|Toby Fox
编程协助|Easynam
引擎|GB Studio|Chris Maltby
教程参考|Robert Doman
特别鸣谢|Easynam|Cy
   感谢游玩！
推|拉
小艾后日谈|凯娜后日谈|王子后日谈|梦中战斗
虚无|赛伊|赛伊三
…？
这股不安是怎么回事？
有些不对劲……
可是……
又如此熟悉。
……
有人在吗？
你……是谁？
城镇骑士战后|家中梦醒后|家中孤独后|虚空
家中孤独后|家中城堡后|凯娜连枷战后|地道骑士战前
序章梦醒后|家中狼战后|山顶|山上龙战后
狼|龙|晨星锤|骑士长
给鱼|不给
是|否
克莱尔制药|克莱尔战斗|泽拉训练|艾莫特菜园
好结局|结局Ａ|结局Ｂ|结局Ｃ
是|否
给|不给
白裙|黑裙|背带裤|外套
看看|算了
欢快|打击乐|回忆|房间
敲门|小魔法|爆炸|龙|坠落|火焰|物品|跳跃
雷声|跳跃|呼啸|掉落|传送门|开场|嗖声|风声""".splitlines()
seen = {}
for m in re.finditer(rb"\x40\0([^\0]+)\0\x41", d):
    s = m[1]
    a = m.start(1)
    if b"\x01\xff" in s or not re.search(rb"[^\x20-\x7e\n]", s):
        continue
    n = seen.setdefault(s, len(seen))
    val = extras[n]
    if n in [17, 22]:
        continue
    if n == 5:
        prefix = s[:3]
    elif n in range(5, 14):
        prefix = s[:5]
    elif n in range(17, 25):
        prefix = s[:3]
    else:
        prefix = s[:5]
    if b"\x03\x0c\x02" in s:
        val = val.replace("|", "\n", 3).replace("|", "\n\x03\x0c\x02", 1)
    elif b"\x03\x03\x03" in s:
        val = val.replace("|", "\n\x03\x03\x03")
    val = val.replace("|", "\n")
    fid = place("".join(c for c in val if ord(c) >= 32))
    todo.append(
        (
            a,
            prefix + b"xx" + s[len(prefix) + 2 :],
            len(prefix) + 2,
            val,
            fid,
            "E" + str(n),
        )
    )
assert len(seen) == 40


print("groups", len(groups))


def word(x):
    return struct.pack("<H", x)


tb = 0x3C18
d[tb : tb + 15] = d[0x5E1:0x5F0]
for x in [0x462F, 0x46A7]:
    if d[x : x + 2] == word(0x5E1):
        d[x : x + 2] = word(tb)

maps = {}
missing = set()
for j, g in enumerate(groups):
    bank = 107 + j // 4
    base = j % 4 * 4096
    off = bank * 16384 + base
    ptr = base + 16384
    assert d[off : off + 4096] == b"\xff" * 4096
    x = tb + (j + 5) * 3
    d[x : x + 3] = bytes([bank]) + word(ptr)
    data = bytearray(
        b"\x01\xff" + word(ptr + 8) + b"\0\0" + word(ptr + 264) + bytes(256)
    )
    table = maps[6 + j] = {}
    for m, c in enumerate(sorted(g)):
        table[c] = m + 32
        data[8 + m + 32] = m
        im = Image.new("1", (8, 8), 1)
        ImageDraw.Draw(im).text((0, 0), c, font=font, fill=0)
        if im.tobytes() == b"\xff" * 8 and c != " ":
            missing.add(c)
        for l in im.tobytes():
            data.extend([l, l])
    d[off : off + len(data)] = data
assert not missing, missing
assert len(groups) <= 44
for a, s, v, txt, fid, i in todo:
    prefix = s[: v - 2] if v else b""
    b = (
        prefix
        + bytes([2, fid])
        + bytes(maps[fid][c] if ord(c) >= 32 else ord(c) for c in txt)
    )
    r = len(s) - len(b)
    if r < 0:
        raise ValueError(("menu overflow", i, txt))
    if r % 2 and r >= 3:
        b += bytes([3, 2, 2])
        r -= 3
    if r % 2:
        b += b" "
    b += b"\x01\x03" * (r // 2)
    assert len(b) == len(s)
    d[a : a + len(s)] = b

# gfx
import json, collections

A = json.load(open("maps.json"))
base = Image.open("m0.png").crop((32, 128, 64, 136)).tobytes()
orig = open("of-the-world.gbc", "rb").read()
mods = {}
cnt = 0


def put(o, v):
    if o in mods:
        assert mods[o] == v
    mods[o] = v


for n, (addr, w, h, a, b, c, e) in enumerate(A):
    im = Image.open("m%d.png" % n)
    before = im.copy()

    def draw(x, y, t, fg=0, bg=255, width=None, z=1):
        tile = Image.new("L", (width or len(t) * 8, 8), bg)
        ImageDraw.Draw(tile).text((0, 0), t, font=font, fill=fg)
        im.paste(tile.resize((tile.width * z, 8 * z), 0), (x, y))

    hy = h * 8 - 16
    if (
        im.crop((32, hy, 56, hy + 8)).tobytes()
        == base[:0] + Image.open("m0.png").crop((32, 128, 56, 136)).tobytes()
    ):
        draw(32, hy, "体力", 0, 255, 24)
        draw(104, hy, "物品", 0, 255, 16)
    elif n in (52, 57, 59, 61):
        for j, t in enumerate(["主页", "烘焙", "日记", "旅行"]):
            draw(
                0,
                56 + j * 24,
                " " + t,
                255 if j == [59, 52, 57, 61].index(n) else 0,
                170 if j == [59, 52, 57, 61].index(n) else 255,
                40,
            )
        draw(0, 32, "缇米", 255, 170, 24)
        draw(32, 32, "博客", 85, 255, 32)
        if n in (52, 61):
            draw(48, 48, "点一个看看！", width=80)
            for j, t in enumerate(
                ["蛋糕", "曲奇", "可颂"] if n == 52 else ["美国", "日本", "欧洲"]
            ):
                draw(48, 104 + j * 16, t, 255, 170, 80)
        elif n == 57:
            for j, t in enumerate(
                [
                    "今天吃了个",
                    "甜甜圈。",
                    "很好玩。",
                    "",
                    "明天我要",
                    "去惹点",
                    "麻烦。",
                    "",
                ]
            ):
                draw(48, 64 + 8 * j, t, width=80)
            draw(96, 136, "—缇米", width=32)
        else:
            for j, t in enumerate(
                ["欢迎光临", "我的博客", "", "谢谢你", "来看我！", ""]
            ):
                draw(48, 56 + 8 * j, t, width=80)
            draw(96, 128, "—缇米", width=32)
    elif n == 58:
        for j, t in enumerate(
            ["螃蟹", "香蕉", "鸟", "苹果", "虾", "牛奶", "鱼", "鸡蛋", "魔药"]
        ):
            draw([26, 73, 121][j % 3], 40 + 16 * (j // 3), t, width=[22, 31, 31][j % 3])
        draw(32, 88, "材料对照表", 0, 85, 64)
    elif n == 91:
        for j, t in enumerate(["保存", "退出"]):
            draw(100, 58 + 24 * j, " " + t, 170, 0, 33)
        for j in (66, 67, 68, 90, 91, 92):
            ImageDraw.Draw(im).rectangle((100, j, 132, j), 0)
    elif n in [69, 106, 248]:
        for x, t, sw in [
            (
                0,
                ["得分", "体力", "进度"][[69, 106, 248].index(n)],
                [40, 44, 52][[69, 106, 248].index(n)],
            ),
            (100, "时间", 30),
        ]:
            ImageDraw.Draw(im).rectangle((x, 124, x + sw - 1, 135), 0)
            draw(x + 4, 126, t, 255, 0)
    elif n == 112:
        draw(32, 16, " 首领", 255, 170, 88 // 2, 2)
        draw(40, 40, " 测试", 255, 170, 88 // 2, 2)
    elif n in [122, 126, 127, 128]:
        draw(32, 48, "终", 255 - im.getpixel((32, 48)), im.getpixel((32, 48)), 24)
    elif n == 181:
        draw(8, 56, "制作人员", width=56)
    elif n == 195:
        ImageDraw.Draw(im).rectangle((41, 75, 63, 85), 255)
        draw(44, 76, "特卖", 170)
    elif n == 242:
        ImageDraw.Draw(im).rectangle((8, 42, 74, 61), 0)
        ImageDraw.Draw(im).rectangle((88, 43, 151, 61), 0)
        draw(24, 44, "游戏", 255, 0, z=2)
        draw(104, 44, "结束", 255, 0, z=2)
    elif n == 177:
        for x, y, t, l in [
            (56, 40, "制作人员", 56),
            (24, 64, "作", 16),
            (0, 160, "故事", 48),
            (0, 176, "美术", 32),
            (0, 192, "音乐", 48),
            (0, 224, "住民", 64),
            (0, 232, "旋律", 72),
            (0, 264, "编程", 48),
            (0, 272, "协助", 48),
            (0, 312, "引擎", 56),
            (0, 360, "教程", 72),
            (0, 368, "参考", 72),
            (0, 408, "特别", 64),
            (0, 416, "鸣谢", 64),
            (40, 544, "感谢游玩！", 80),
            (32, 552, "", 104),
        ]:
            draw(x, y, t, width=l)
    else:
        continue
    cnt += 1
    im.save("g%d.png" % n)
    tiles = collections.defaultdict(dict)
    for j in range(w * h):
        x = j % w * 8
        y = j // w * 8
        box = x, y, x + 8, y + 8
        f = b if orig[e + j] & 8 else a
        idx = orig[c + j]
        ct = int.from_bytes(orig[f : f + 2], "little")
        k = idx if idx < 192 else idx + ct - 256
        u = im.crop(box).tobytes()
        old = before.crop(box).tobytes()
        tiles[f].setdefault(k, {}).setdefault((u, u == old), []).append(j)
    for f, ts in tiles.items():
        loc = {}
        free = []
        new = []
        for k, uses in ts.items():
            for (u, same), js in sorted(uses.items(), key=lambda x: -x[0][1]):
                if same:
                    loc[u] = k
                else:
                    new.append((u, js, k))
            if not any(same for u, same in uses):
                free.append(k)
        if n in (57, 177):
            pos = (118 if n == 57 else 119) * 16384
            ct = int.from_bytes(orig[f : f + 2], "little")
            d[pos : pos + 2 + 16 * ct] = orig[f : f + 2 + 16 * ct]
            d[addr + 2 : addr + 5] = bytes([pos // 16384, 0, 64])
            f = pos
            free = list(range(127, ct - 1, -1)) + free
        for u, js, k in new:
            if u not in loc:
                if not free:
                    raise ValueError(("tile overflow", n))
                q = k if k in free else free[-1]
                free.remove(q)
                loc[u] = q
                if n in (57, 177):
                    d[f : f + 2] = word(
                        max(ct, q + 1, int.from_bytes(d[f : f + 2], "little"))
                    )
                for y in range(8):
                    for bit in range(2):
                        put(
                            f + 2 + q * 16 + y * 2 + bit,
                            sum(
                                (((255 - u[y * 8 + x]) // 85 >> bit) & 1) << (7 - x)
                                for x in range(8)
                            ),
                        )
            for j in js:
                if loc[u] != k:
                    put(c + j, loc[u])
for o, v in mods.items():
    d[o] = v
print("images", cnt)


# buttons

for col, label in enumerate(("开始游戏", "读取存档")):
    pic = Image.new("1", (32, 8), 0)
    ImageDraw.Draw(pic).text((0, 0), label, font=font, fill=1)
    for r in range(2):
        start = 0x94D24 + 80 * (col + r * 2)
        old = d[start : start + 80]
        new = bytearray(old)
        for x in range(3, 37):
            for y in range(4, 12):
                if y // 8 != r:
                    continue
                b = x // 8 * 16 + y % 8 * 2
                mask = 128 >> (x % 8)
                for k in (b, b + 1):
                    new[k] &= 255 - mask
                    if 4 <= x < 36 and pic.getpixel((x - 4, y - 4)):
                        new[k] |= mask
        assert d.count(old) == 2
        d[:] = d.replace(old, new)

d[334:336] = b"\0\0"
d[334:336] = word(sum(d) % 65536)[::-1]
open("of-the-world-zh.gbc", "wb").write(d)
