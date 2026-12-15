"""Build a Chinese GBC and a compressed XOR delta from a verified original."""

from pathlib import Path
import argparse, gzip, hashlib, shutil, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parent
SOURCE = "d8445f1d8bae56300a263c2feaa7778dae49fe43c5732f4f820fb24ecc93c716"
TARGET = "65f236d027693f489f928aa1cc15125c93802e38de5ea57c08b2092db4e4e7a7"
FONT = "0e69c161fca634e3937acbed40e7e0a4786c96e7ccc4136d00c8cafab99896d7"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom", type=Path)
    p.add_argument("font", type=Path)
    p.add_argument(
        "--check",
        action="store_true",
        help="require exact v1.0.0 output and verify the bundled patch",
    )
    args = p.parse_args()
    original = args.rom.read_bytes()
    if sha(original) != SOURCE:
        sys.exit("Expected the supported A/B GBC source. See README.")
    if sha(args.font.read_bytes()) != FONT:
        sys.exit("Font SHA-256 mismatch.")
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        (tmp / "of-the-world.gbc").write_bytes(original)
        shutil.copyfile(args.font, tmp / "fusion.ttf")
        for src in (ROOT / "src").iterdir():
            if src.suffix in (".tsv", ".py"):
                shutil.copyfile(src, tmp / src.name)
        for step in ["scan.py", "compile_rom.py"]:
            subprocess.run([sys.executable, "-X", "utf8", step], cwd=tmp, check=True)
        out = (tmp / "of-the-world-zh.gbc").read_bytes()
    if len(out) != len(original) or (
        sum(out[:334] + out[336:]) & 65535
    ) != int.from_bytes(out[334:336], "big"):
        sys.exit("Invalid output")
    delta = bytes(x ^ y for x, y in zip(original, out))
    if args.check and (
        sha(out) != TARGET
        or gzip.decompress((ROOT / "patch/zh.gz").read_bytes()) != delta
    ):
        sys.exit("Release mismatch")
    dest = ROOT / "build"
    dest.mkdir(exist_ok=True)
    (dest / "zh.gz").write_bytes(gzip.compress(delta, mtime=0))
    (dest / "of-the-world-zh.gbc").write_bytes(out)
    print("Output:", dest, sha(out))


if __name__ == "__main__":
    main()
