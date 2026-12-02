#!/usr/bin/env python3
"""Preview HUD info (lobby / Battle Royale) -- layout SAMA dengan Hud.buildInfo (Java), dirender pakai aset pack.
Jalanin: python3 preview_br.py  (butuh Pillow). Output: preview_hud_br_1.png, preview_hud_br_2.png
Catatan: font di sini cuma pendekatan (font vanilla Minecraft gak ada di repo); posisi/ukuran = hitungan asli.
"""
import random
from PIL import Image, ImageDraw, ImageFont

S = 2                       # 1 px GUI = 2 px gambar
INFO_W, LOGO_ADV, G8 = 113, 37, 9
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
CAP = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 12)
MAX_ROWS_FONT = 6


def width(s):
    w = 0
    for ch in s:
        if ch in " I": w += 4
        elif ch in "i!.,:;|": w += 2
        elif ch in "l'": w += 3
        elif ch == "t": w += 4
        elif ch in "fk": w += 5
        else: w += 6
    return w


def img(name):
    return Image.open(name + ".png").convert("RGBA")


def tint(im, rgb):
    r, g, b, a = im.split()
    return Image.merge("RGBA", (r.point(lambda v: v * rgb[0] // 255), g.point(lambda v: v * rgb[1] // 255),
                                b.point(lambda v: v * rgb[2] // 255), a))


def hexrgb(v):
    return ((v >> 16) & 255, (v >> 8) & 255, v & 255)


def fit_name(name, mx):
    out, used = "", 0
    for ch in name:
        ch = ch if 0x20 <= ord(ch) < 0x7F else "?"
        cw = width(ch)
        if used + cw > mx: break
        out += ch; used += cw
    return out


class Scene:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.im = Image.new("RGBA", (W * S, H * S))
        self.d = ImageDraw.Draw(self.im)
        random.seed(W * 7 + H)
        for y in range(H * S):
            t = y / (H * S * 0.62)
            t = min(1, t)
            c = (int(118 + 75 * t), int(170 + 45 * t), int(238 - 8 * t))
            self.d.line([(0, y), (W * S, y)], fill=c)
        gy = int(H * 0.6)
        for ty in range(gy, H + 16, 16):
            for tx in range(0, W + 16, 16):
                if ty == gy:
                    base = (random.randint(84, 112), random.randint(150, 175), random.randint(60, 80))
                else:
                    k = random.randint(-14, 14)
                    base = (120 + k, 84 + k, 56 + k)
                self.d.rectangle([tx * S, ty * S, (tx + 16) * S - 1, (ty + 16) * S - 1], fill=base)
                self.d.rectangle([tx * S, ty * S, (tx + 16) * S - 1, (ty + 16) * S - 1], outline=tuple(max(0, v - 18) for v in base))
        self.d.rectangle([(W // 2 - 91) * S, (H - 22) * S, (W // 2 + 91) * S, H * S], fill=(38, 38, 40))

    def paste(self, im, x, y, w=None, h=None, smooth=False):
        w = w or im.width; h = h or im.height
        im = im.resize((int(w * S), int(h * S)), Image.LANCZOS if smooth else Image.NEAREST)
        self.im.alpha_composite(im, (int(x * S), int(y * S)))

    def text(self, s, x, top, rgb, strike=False):
        cx = x
        for ch in s:
            gw = self.d.textlength(ch, font=FONT) / S          # center glyph di slot advance-nya
            off = max(-1, (width(ch) - 1 - gw) / 2)
            for (ox, col) in ((1, tuple(v // 4 for v in rgb)), (0, rgb)):
                self.d.text(((cx + off + ox) * S, (top + ox) * S - 3), ch, font=FONT, fill=col)
            cx += width(ch)
        if strike:
            self.d.line([(x * S, (top + 4) * S), (cx * S, (top + 4) * S)], fill=rgb, width=S)

    def panel_new(self, phase, timer, alive_txt, border_txt, bar_frac=0.6, kills=3):
        """Panel BR (sama kayak Hud.buildBr): baris ZONA, bar kuning countdown tepat di bawahnya, baru baris ALIVE.
        Posisi vertikal = hitungan asli font pack (r = jarak dari atas panel, ascent = 10 - r): ZONA r=2, bar r=11, ALIVE r=18, panel 150x32."""
        x0 = self.W // 2 - 75
        PY = 4                      # panel digambar mulai y=4 di preview
        Z, BAR, A = PY + 2, PY + 11, PY + 18
        self.paste(img("hud_panel_br"), x0, PY)
        brs = img("hud_br")
        self.paste(brs.crop((0, 0, 8, 8)), x0 + 6, Z)
        self.text(phase, x0 + 6 + 10, Z, (255, 200, 80))
        self.text(timer, x0 + 150 - 6 - width(timer), Z, (255, 255, 255))
        # bar waktu zona (hud_bar.png: 10px per chunk, 13 chunk)
        bar = img("hud_bar")
        bx = x0 + (150 - 130) // 2
        fill = int(round(bar_frac * 130))
        for i in range(13):
            k = max(0, min(10, fill - i * 10))
            self.paste(bar.crop((k * 10, 0, k * 10 + 10, 5)), bx + i * 10, BAR)
        self.paste(img("hud_alive"), x0 + 6, A)
        self.text("ALIVE ", x0 + 6 + 10, A, (128, 200, 255))
        self.text(alive_txt, x0 + 6 + 10 + width("ALIVE "), A, (255, 255, 255))
        # kill (tengkorak) di tengah celah ALIVE <-> ukuran zona (sama kayak Hud.buildBr)
        ks = str(kills)
        kw = 9 + 2 + width(ks)
        x_alive_end = 6 + 9 + 2 + width("ALIVE " + alive_txt)
        x_border_icon = 150 - 7 - width(border_txt) - 2 - 9
        gap = x_border_icon - x_alive_end
        xk = x_alive_end + (gap - kw) // 2 if gap >= kw + 8 else x_alive_end + 4
        self.paste(brs.crop((16, 0, 24, 8)), x0 + xk, A)
        self.text(ks, x0 + xk + 11, A, (255, 255, 255))
        xt = x0 + 150 - 7 - width(border_txt)
        self.paste(img("hud_border"), xt - 2 - 8, A)
        self.text(border_txt, xt, A, (255, 255, 255))

    def panel(self, panel_png, lines, bar_frac=0.6):
        """Panel BR sebelum PVP: baris ZONA, bar kuning di bawahnya, baris PVP/ALIVE (posisi asli, lihat panel_new)."""
        x0 = self.W // 2 - 75
        PY = 4
        self.paste(img(panel_png), x0, PY)
        bar = img("hud_bar"); bx = x0 + 10; fill = int(round(bar_frac * 130))
        for i in range(13):
            k = max(0, min(10, fill - i * 10))
            self.paste(bar.crop((k * 10, 0, k * 10 + 10, 5)), bx + i * 10, PY + 11)
        for (l, r_, col), top in zip(lines, (PY + 2, PY + 18)):
            self.text(l, x0 + 6, top, col)
            self.text(r_, x0 + 150 - 6 - width(r_), top, (255, 255, 255))

    def info(self, xoff, team, tcol, rows=None, hidden=0, online=12, date="30/11/2026", time="18:41"):
        x0 = self.W // 2 + xoff
        logo_x = INFO_W - LOGO_ADV
        right = logo_x - 4
        white, grey = (255, 255, 255), (221, 227, 238)
        self.paste(img("hud_info_logo"), x0 + logo_x, 3, 36, 42, smooth=True)
        # baris A
        wa = width(date) + 3 + G8
        xa = x0 + max(0, right - wa)
        self.text(date, xa, 15, white); self.paste(img("hud_info_cal"), xa + width(date) + 3, 15)
        # baris B
        pl = str(online)
        wb = width(time) + 3 + G8 + 5 + width(pl) + 3 + G8
        xb = x0 + max(0, right - wb)
        self.text(time, xb, 25, white)
        xb += width(time) + 3; self.paste(img("hud_info_clock"), xb, 25)
        xb += G8 + 5; self.text(pl, xb, 25, grey)
        xb += width(pl) + 3; self.paste(img("hud_info_users"), xb, 25)
        # plate team
        if team:
            text = team.upper(); content = 8 + 4 + width(text)
            n = max(2, -(-(content + 12 - 8) // 8)); plate = 8 + 8 * n
            px0 = x0 + INFO_W - plate; tc = hexrgb(tcol); x = px0
            self.paste(tint(img("hud_team_l"), tc), x, 48); x += 4
            for _ in range(n):
                self.paste(tint(img("hud_team_m"), tc), x, 48); x += 8
            self.paste(tint(img("hud_team_r"), tc), x, 48)
            tx0 = px0 + (plate - content) // 2
            self.paste(img("hud_team_icon"), tx0, 51); self.text(text, tx0 + 12, 51, white)
        # list player BR: 1 kotak per pemain (sama kayak Hud.buildInfo)
        if rows:
            ico = G8 + 2; mx = INFO_W - 14 - ico
            n0 = min(len(rows), MAX_ROWS_FONT - 1)
            shown = [fit_name(n, mx) for n, _ in rows[:n0]]
            content = max(ico + width(x) for x in shown)
            if team: content = max(content, 8 + 4 + width(team.upper()))
            nm = max(2, -(-(content + 12 - 8) // 8)); boxw = 8 + 8 * nm
            bx = x0 + INFO_W - boxw
            base_t = tuple(int(v * 0.55 + 0.5) for v in hexrgb(tcol))
            for i in range(n0):
                top = 65 + 15 * i; alive = rows[i][1]
                bt = base_t if alive else (0x6E, 0x23, 0x23)
                x = bx
                self.paste(tint(img("hud_team_l"), bt), x, top); x += 4
                for _ in range(nm):
                    self.paste(tint(img("hud_team_m"), bt), x, top); x += 8
                self.paste(tint(img("hud_team_r"), bt), x, top)
                self.paste(img("hud_info_ok" if alive else "hud_info_dead"), bx + 6, top + 3)
                self.text(shown[i], bx + 6 + ico, top + 3, white if alive else (255, 85, 85), strike=not alive)
            if hidden:
                self.text(f"+{hidden} lagi", bx + 6, 65 + 15 * n0 + 3, grey)
        return x0 + INFO_W

    def caption(self, s, ok):
        self.d.text((6, self.H * S - 16), s, font=CAP, fill=(255, 255, 255))
        self.d.rectangle([0, 0, self.W * S - 1, self.H * S - 1], outline=(220, 30, 30) if not ok else (30, 200, 80), width=2)


def hud_rows(players, me, cap, my_team=None):
    """Sama kayak BattleRoyaleGame.hudRows + TeamHud: mode team = anggota team sendiri, viewer paling atas."""
    ps = [p for p in players if not my_team or p[2] == my_team]
    over = len(ps) > cap
    ps = sorted(ps, key=lambda p: (0 if p[0] == me else 1, 1 if over and not p[1] else 0))
    rows = [(n, a) for n, a, _ in ps]
    return rows[:cap], max(0, len(rows) - cap)


def bottom_hud(sc, edge_i, edge_col, center_i, edge_txt, center_txt):
    """Sama kayak Hud.buildBrBottom: [panah+TEPI jarak] ........ [panah+TENGAH jarak], panel 160x13 di atas hotbar."""
    BW = 160
    x0 = sc.W // 2 - BW // 2
    y0 = sc.H - 22 - 4 - 13 - 12
    sc.paste(img("hud_bottom"), x0, y0)
    arr = img("hud_arrows")
    ty = y0 + 3
    x = x0 + 6
    sc.paste(tint(arr.crop((edge_i * 8, 0, edge_i * 8 + 8, 8)), edge_col), x, ty + 1); x += 11
    sc.text(edge_txt, x, ty, edge_col)
    cyan = (0x5A, 0xD2, 0xFF)
    x = x0 + BW - 6 - width(center_txt) - 2 - 9
    sc.paste(tint(arr.crop((center_i * 8, 0, center_i * 8 + 8, 8)), cyan), x, ty + 1); x += 11
    sc.text(center_txt, x, ty, cyan)


def scene_bottom(W, H, label, edge_i, edge_col, center_i, kills, edge_txt, center_txt):
    sc = Scene(W, H)
    sc.panel_new("ZONA 1 12:30", "34:10", "8/12", "120m", kills=kills)
    sc.info(77, "ARENA", GOLD, hud_rows(TEAM + OTHERS, "ZetGaming", 4, "ARENA")[0], 0, 12)
    # hotbar
    hx = W // 2 - 91
    sc.d.rectangle([hx * S, (H - 22) * S, (hx + 182) * S, (H - 1) * S], fill=(40, 40, 42), outline=(10, 10, 10))
    for i in range(9):
        sc.d.rectangle([(hx + 1 + i * 20) * S, (H - 21) * S, (hx + 20 + i * 20) * S, (H - 2) * S], outline=(90, 90, 92))
    bottom_hud(sc, edge_i, edge_col, center_i, edge_txt, center_txt)
    sc.caption(label, True)
    return sc.im.convert("RGB")


def scene_new(W, H, label, team, tcol, players, border_txt, my_team="ARENA", cap=4):
    sc = Scene(W, H)
    sc.panel_new("ZONA 1 12:30", "34:10", "8/12", border_txt)
    rows, hidden = hud_rows(players, "ZetGaming", cap, my_team)
    edge = sc.info(77, team, tcol, rows, hidden, 12)
    sc.caption(label, edge <= W)
    return sc.im.convert("RGB")


def scene(W, H, label, team, tcol, players, cap=4, my_team=None, me='ZetGaming', xoff=77, panel_lines=None, online=12):
    sc = Scene(W, H)
    sc.panel("hud_panel_br", panel_lines or [("ZONA 1 12:30", "34:10", (255, 200, 80)), ("PVP ON", "8/12", (255, 85, 85))])
    rows, hidden = hud_rows(players, me, cap, my_team)
    edge = sc.info(xoff, team, tcol, rows, hidden, online)
    ok = edge <= W
    sc.caption(f"{label} - GUI {W}x{H}" + ("" if ok else "  [KEPOTONG]"), ok)
    return sc.im.convert("RGB")


def stack(ims, out):
    gap = 8
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    c = Image.new("RGB", (w, h), (18, 18, 18)); y = 0
    for i in ims:
        c.paste(i, (0, y)); y += i.height + gap
    c.save(out)


TEAM = [("ZetGaming", True, "ARENA"), ("Rexx_ID", True, "ARENA"), ("Nando", False, "ARENA"), ("Kiko", True, "ARENA")]
OTHERS = [("AlphaWolf", True, "B"), ("Budi_77", False, "B"), ("Sniper_ID", True, "C"), ("Dimas", False, "C")]
GOLD = 0xFFAA00

if __name__ == "__main__":
    stack([scene(427, 240, "BR team ARENA (4 member)", "ARENA", GOLD, TEAM + OTHERS, my_team="ARENA"),
           scene(585, 270, "BR - HP landscape", "ARENA", GOLD, TEAM + OTHERS, my_team="ARENA"),
           scene(380, 240, "BR - batas aman", "ARENA", GOLD, TEAM + OTHERS, my_team="ARENA")], "preview_hud_br_1.png")
    longn = [("ZetGaming", True, "ARENA"), ("LongNameFifteen01", True, "ARENA"), ("WWWWWWWWWWWWWWWW", False, "ARENA"),
             ("iiiiiiiiiiiiiiii", False, "ARENA")]
    solo = [(n, a, "x") for n, a, _ in TEAM + OTHERS]
    stack([scene(380, 214, "STRESS nama panjang, 4 member (GUI paling kecil yg aman)", "ARENA", GOLD, longn, my_team="ARENA", online=48),
           scene(585, 270, "SOLO (tanpa team): 8 player, max 4 + '+N lagi'", "SOLO", GOLD, solo, online=8)], "preview_hud_br_2.png")
    stack([scene_new(427, 240, "SETELAH PVP aktif: ALIVE + ukuran border (GUI 427x240)", "ARENA", GOLD, TEAM + OTHERS, "120m"),
           scene_new(427, 240, "Border udah mengecil (GUI 427x240)", "ARENA", GOLD, TEAM + OTHERS, "35m")], "preview_hud_alive_border.png")
    G, Y, R = (0x55, 0xFF, 0x55), (0xFF, 0xAA, 0x00), (0xFF, 0x55, 0x55)
    stack([scene_bottom(427, 240, "Di dalam zona: tepi ke kanan (hijau), tengah ke kiri-depan", 2, G, 7, 3, "TEPI 42m", "TENGAH 58m"),
           scene_bottom(427, 240, "Mepet tepi: tepi di depan (kuning), tengah ke belakang", 0, Y, 4, 12, "TEPI 9m", "TENGAH 111m"),
           scene_bottom(427, 240, "Di luar zona: tepi kiri (merah), tengah kanan-belakang", 6, R, 3, 0, "LUAR 7m", "TENGAH 64m")], "preview_hud_bottom.png")
    print("ok")
