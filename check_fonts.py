"""Cek semua font bitmap di pack-build sebelum di-zip. Gagal = build berhenti.

Aturan Minecraft yang bikin glyph jadi KOTAK kalau dilanggar:
  - 1 glyph (satu sel bitmap) harus muat di tekstur font 256x256 px
  - ascent tidak boleh lebih besar dari height
  - semua baris `chars` sama panjang, dan ukuran gambar habis dibagi jumlah baris/kolom
  - file png harus ada
"""
import glob
import json
import os
import struct
import sys

ROOT = "pack-build/assets/jingarena"


def png_size(path):
    """Baca lebar/tinggi dari header PNG (tanpa Pillow, biar jalan di runner GitHub)."""
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("bukan PNG valid: " + path)
    return struct.unpack(">II", head[16:24])


errors = []

for jf in sorted(glob.glob(ROOT + "/font/*.json")):
    name = os.path.basename(jf)
    for p in json.load(open(jf, encoding="utf8"))["providers"]:
        if p["type"] != "bitmap" or p["file"].startswith("minecraft:"):
            continue
        ns, path = p["file"].split(":", 1)
        png = "pack-build/assets/%s/textures/%s" % (ns, path)
        if not os.path.isfile(png):
            errors.append("%s: file tidak ada: %s" % (name, p["file"]))
            continue
        rows = p["chars"]
        if len({len(r) for r in rows}) != 1:
            errors.append("%s: baris chars beda panjang (%s)" % (name, p["file"]))
            continue
        w, h = png_size(png)
        cols = len(rows[0])
        if w % cols or h % len(rows):
            errors.append("%s: ukuran %dx%d gak habis dibagi %d kolom x %d baris (%s)" % (name, w, h, cols, len(rows), p["file"]))
            continue
        cw, ch = w // cols, h // len(rows)
        if cw > 256 or ch > 256:
            errors.append("%s: glyph %dx%d > 256 (jadi KOTAK di game): %s" % (name, cw, ch, p["file"]))
        if p.get("ascent", 0) > p.get("height", 8):
            errors.append("%s: ascent %s > height %s (%s)" % (name, p.get("ascent"), p.get("height"), p["file"]))

if errors:
    print("FONT BERMASALAH:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("Font OK: semua glyph <= 256px")
