#!/usr/bin/env python3
"""Generate aset HUD info (logo server + ikon kalender/jam/pemain) + font hud_info_*.json.
Logo sumber: jing_logo_src.png (PNG transparan). Jalanin: python3 gen_info.py (butuh Pillow).

Layout (pixel GUI, relatif atas layar; bossbar teks y=3, baseline = 10 => ascent = 10 - top):
  logo      top 3   (tinggi 42, di KANAN)
  baris A   top 15  (tanggal + ikon kalender, di kiri logo)
  baris B   top 25  (jam + ikon jam, jumlah pemain + ikon)
  plate team top 48 (tinggi 13), teks/ikon shield top 51
  list player BR: kotak ke-i top 65 + 15*i (tinggi 13, teks/ikon top+3) (i = 0..MAX_ROWS-1), tiap baris = 1 font hud_info_p<i>
                  (ikon hidup \ue084 hijau / ikon mati \ue085 merah X + nama pemain)
"""
import json
from PIL import Image

LOGO_H = 42            # tinggi logo di layar (GUI px)
TEX_H = 168            # tekstur 4x biar tajam
TEX_W = 144            # => lebar tampil 24 px (advance 25)

ICONS = {
    "cal": [
        "..L..L..",
        "BBBBBBBB",
        "BBBBBBBB",
        "WWWWWWWW",
        "WLWLWLWW",
        "WWWWWWWW",
        "WLWLWWWW",
        "WWWWWWWW",
    ],
    "clock": [
        "..BBBB..",
        ".BWWWWB.",
        "BWWBWWWB",
        "BWWBWWWB",
        "BWWBBBWB",
        "BWWWWWWB",
        ".BWWWWB.",
        "..BBBB..",
    ],
    "users": [
        "..WW.LL.",
        ".WWWWLLL",
        ".WWWWLLL",
        "..WW.LL.",
        ".WWWWLLL",
        "WWWWWWLL",
        "WWWWWWLL",
        "........",
    ],
    # indikator list player Battle Royale: hidup = titik hijau, mati = X merah
    "ok": [
        "........",
        "..GGGG..",
        ".GGGGGG.",
        ".GGGGGG.",
        ".GGGGGG.",
        "..GGGG..",
        "........",
        "........",
    ],
    "dead": [
        "RR....RR",
        ".RR..RR.",
        "..RRRR..",
        "...RR...",
        "..RRRR..",
        ".RR..RR.",
        "RR....RR",
        "........",
    ],
}
PAL = {"B": (88, 150, 255, 255), "L": (150, 200, 255, 255), "W": (255, 255, 255, 255),
       "G": (85, 255, 85, 255), "R": (255, 70, 70, 255)}
LIST_TOP, ROW_PITCH, MAX_ROWS = 65, 15, 6   # kotak 13 px + jarak 2


def icon(rows):
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in PAL:
                px[x, y] = PAL[ch]
    return im


def logo():
    src = Image.open("jing_logo_src.png").convert("RGBA")
    src = src.crop(src.getbbox())
    s = min(TEX_W / src.width, TEX_H / src.height)
    nw, nh = max(1, round(src.width * s)), max(1, round(src.height * s))
    src = src.resize((nw, nh), Image.LANCZOS)
    out = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    out.paste(src, ((TEX_W - nw) // 2, (TEX_H - nh) // 2), src)
    out.save("hud_info_logo.png")
    print("logo", nw, nh, "tampil", TEX_W * LOGO_H // TEX_H, "x", LOGO_H)


def main():
    logo()
    for n, rows in ICONS.items():
        icon(rows).save(f"hud_info_{n}.png")

    base = json.load(open("hud.json"))["providers"]
    space = {"type": "space", "advances": {" ": 4}}

    def ascii_p(ascent):
        p = dict(base[1])
        p["ascent"] = ascent
        p["height"] = 8
        return p

    def bm(f, ch, ascent, height):
        return {"type": "bitmap", "file": "jingarena:font/" + f, "ascent": ascent,
                "height": height, "chars": [ch]}

    def save(name, providers):
        with open(f"{name}.json", "w") as f:
            json.dump({"providers": providers}, f, indent=2)

    A_TOP, B_TOP, PLATE_TOP = 15, 25, 48
    asc = lambda top: 10 - top

    save("hud_info_logo", [space, bm("hud_info_logo.png", "\ue080", asc(3), LOGO_H)])
    save("hud_info_a", [space, ascii_p(asc(A_TOP)),
                        bm("hud_info_cal.png", "\ue081", asc(A_TOP), 8)])
    save("hud_info_b", [space, ascii_p(asc(B_TOP)),
                        bm("hud_info_clock.png", "\ue082", asc(B_TOP), 8),
                        bm("hud_info_users.png", "\ue083", asc(B_TOP), 8)])
    save("hud_info_plate", [space, ascii_p(asc(PLATE_TOP + 3)),
                            bm("hud_team_l.png", "\ue070", asc(PLATE_TOP), 13),
                            bm("hud_team_m.png", "\ue071", asc(PLATE_TOP), 13),
                            bm("hud_team_r.png", "\ue072", asc(PLATE_TOP), 13),
                            bm("hud_team_icon.png", "\ue073", asc(PLATE_TOP + 3), 8)])

    # list player Battle Royale: tiap baris = kotak (plate l/m/r) + ikon + nama, 1 font per baris
    for i in range(MAX_ROWS):
        top = LIST_TOP + ROW_PITCH * i
        save(f"hud_info_p{i}", [space, ascii_p(asc(top + 3)),
                                bm("hud_team_l.png", "\ue070", asc(top), 13),
                                bm("hud_team_m.png", "\ue071", asc(top), 13),
                                bm("hud_team_r.png", "\ue072", asc(top), 13),
                                bm("hud_info_ok.png", "\ue084", asc(top + 3), 8),
                                bm("hud_info_dead.png", "\ue085", asc(top + 3), 8)])


if __name__ == "__main__":
    main()
