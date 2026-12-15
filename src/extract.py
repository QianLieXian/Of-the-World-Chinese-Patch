import re, sys

d = bytearray(open("of-the-world.gbc", "rb").read())
D = {}
R = []
for m in re.finditer(rb"\x40\0([^\0]+)\0\x41", d):
    s = m[1]
    a = m.start(1)
    if not m[1].startswith(b"\x01\x01\x02") and d[a - 4 : a] != b"\x85\x01@\0":
        continue
    avatar = s.find(b"\x01\xff\x02\x01") + 4
    if avatar == 3:
        avatar = 0
    b = s[avatar:]
    if not avatar and re.search(rb"[^\x20-\x7e\n]", b):
        continue
    k = " ".join(b.decode().split())
    if re.search("[a-zA-Z]", k):
        D.setdefault(k, len(D))
        R.append((a, s, avatar, k))
print(len(D), len(R))
open("en.txt", "w", encoding="utf8").write("\n".join(D))
