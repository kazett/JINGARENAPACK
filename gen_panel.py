import json
from PIL import Image, ImageDraw, ImageFont, ImageChops

K = 4
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))

def glass(w, h, r, top, bot, edge, edge_w):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for y in range(h):
        ld.line([(0, y), (w, y)], fill=lerp(top, bot, y / max(1, h - 1)))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    im.paste(layer, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, outline=edge, width=edge_w)
    hl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    for i in range(int(h * 0.35)):
        a = int(70 * (1 - i / (h * 0.35)))
        hd.line([(r // 2, edge_w + 1 + i), (w - r // 2, edge_w + 1 + i)], fill=(170, 225, 255, a))
    hl.putalpha(ImageChops.multiply(hl.getchannel('A'), m))
    im = Image.alpha_composite(im, hl)
    return im

def icon_pof(d, cx, cy, u):
    pts = [(-11, 7), (-11, -6), (-5, 0), (0, -9), (5, 0), (11, -6), (11, 7)]
    d.polygon([(cx + x * u, cy + y * u) for x, y in pts], fill=(255, 255, 255, 255))
    d.rounded_rectangle([cx - 11 * u, cy + 9 * u, cx + 11 * u, cy + 12 * u], radius=u, fill=(255, 255, 255, 255))

def arrow(d, x0, x1, y, u):
    d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 255), width=int(2.2 * u))
    s = 1 if x1 > x0 else -1
    d.polygon([(x1 + s * 3 * u, y), (x1 - s * 1 * u, y - 4 * u), (x1 - s * 1 * u, y + 4 * u)], fill=(255, 255, 255, 255))

def icon_ds(d, cx, cy, u):
    arrow(d, cx - 10 * u, cx + 7 * u, cy - 5 * u, u)
    arrow(d, cx + 10 * u, cx - 7 * u, cy + 5 * u, u)

def icon_mace(d, cx, cy, u):
    d.line([(cx - 9 * u, cy + 10 * u), (cx + 3 * u, cy - 2 * u)], fill=(255, 255, 255, 255), width=int(3 * u))
    d.ellipse([cx - 1 * u, cy - 12 * u, cx + 12 * u, cy + 1 * u], fill=(255, 255, 255, 255))
    for ang in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
        px, py = cx + 5.5 * u + ang[0] * 8 * u, cy - 5.5 * u + ang[1] * 8 * u
        d.ellipse([px - 1.6 * u, py - 1.6 * u, px + 1.6 * u, py + 1.6 * u], fill=(255, 255, 255, 255))

def icon_br(d, cx, cy, u):
    d.ellipse([cx - 11 * u, cy - 11 * u, cx + 11 * u, cy + 11 * u], outline=(255, 255, 255, 255), width=int(2.2 * u))
    d.ellipse([cx - 5 * u, cy - 5 * u, cx + 5 * u, cy + 5 * u], outline=(255, 255, 255, 255), width=int(2.2 * u))
    d.ellipse([cx - 1.8 * u, cy - 1.8 * u, cx + 1.8 * u, cy + 1.8 * u], fill=(255, 255, 255, 255))

# ---------------------------------------------------------------------------
# PENTING: satu glyph bitmap font Minecraft HARUS muat di tekstur 256x256 px.
# Kalau lebih lebar/tinggi, glyph jadi KOTAK (missing glyph). Jadi:
#   - banner (258x32 GUI px) dipotong 3 tile @ 2x  -> tiap tile 172x64 px
# Susunan glyph ada di Panels.java (banner()).
# ---------------------------------------------------------------------------
OUT = 2                      # px gambar per px GUI di file akhir
TILES = 3
BANNER_W = 258               # GUI px (3 x 86)


def downsample(im):
    return im.resize((im.width * OUT // K, im.height * OUT // K), Image.LANCZOS)


def banner(name, text, icon):
    w, h = BANNER_W * K, 32 * K
    im = glass(w, h, 15 * K, (40, 80, 140, 255), (10, 24, 52, 255), (90, 175, 240, 255), int(1.6 * K))
    tile = glass(24 * K, 24 * K, 7 * K, (130, 225, 255, 255), (40, 120, 210, 255), (200, 240, 255, 255), int(1.2 * K))
    im.alpha_composite(tile, (5 * K, 4 * K))
    d = ImageDraw.Draw(im)
    icon(d, 17 * K, 16 * K, K * 0.78)
    f = ImageFont.truetype(FB, int(14 * K))
    d.text((38 * K, 16 * K), text, font=f, fill=(240, 248, 255, 255), anchor="lm")
    d.line([(38 * K, 28 * K), (210 * K, 28 * K)], fill=(90, 210, 255, 90), width=K)
    im = downsample(im)
    tw = im.width // TILES
    for i in range(TILES):
        im.crop((i * tw, 0, (i + 1) * tw, im.height)).save("panel_banner_%s_%d.png" % (name, i))


banners = [("pof", "PILLAR OF FORTUNE", icon_pof), ("ds", "DEATHSWAP", icon_ds),
           ("mace", "MACE ROULETTE", icon_mace), ("br", "BATTLE ROYALE", icon_br)]
for n, t, ic in banners:
    banner(n, t, ic)

# codepoint: banner  E100 + tipe*3 + tile   (pof, ds, mace, br)
providers = [
    {"type": "reference", "id": "minecraft:default"},
    {"type": "space", "advances": {"\uf800": -1}},   # f800 = rapatin sambungan tile
]
for t, (n, _, _) in enumerate(banners):
    for i in range(TILES):
        providers.append({"type": "bitmap", "file": "jingarena:font/panel_banner_%s_%d.png" % (n, i),
                          "ascent": 19, "height": 32, "chars": [chr(0xE100 + t * 3 + i)]})
json.dump({"providers": providers}, open("panel.json", "w"), indent=2)
print("ok")
