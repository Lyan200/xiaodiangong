#!/usr/bin/env python3
"""Generate PWA icons for 小电工: dark workbench + warm bulb + copper leads."""
from PIL import Image, ImageDraw, ImageFilter

S = 1024
BG = (11, 9, 8, 255)
BULB = (255, 206, 132, 255)
BULB_HI = (255, 236, 200, 150)
COPPER = (196, 122, 72, 255)
COPPER_LT = (233, 168, 110, 255)
SOCKET = (188, 114, 66, 255)
FILAMENT = (148, 86, 38, 255)


def draw_symbol(scale=1.0):
    img = Image.new('RGBA', (S, S), BG)
    cx, cy = S // 2, 470
    r = int(200 * scale)
    # warm glow
    glow = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gr = int(330 * scale)
    gd.ellipse((cx - gr, cy - gr, cx + gr, cy + gr), fill=(255, 186, 92, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    img = Image.alpha_composite(img, glow)

    d = ImageDraw.Draw(img)
    # copper leads (drawn before bulb so bulb overlaps)
    w = max(2, int(26 * scale))
    d.line([(cx - 118 * scale, 860 * scale + (1 - scale) * 100), (cx - 262 * scale, 958 * scale)], fill=COPPER, width=w)
    d.line([(cx + 118 * scale, 860 * scale + (1 - scale) * 100), (cx + 262 * scale, 958 * scale)], fill=COPPER, width=w)
    for px, py in ((cx - 262 * scale, 958 * scale), (cx + 262 * scale, 958 * scale)):
        rr = 30 * scale
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=COPPER_LT)
    # socket
    sw = 122 * scale
    d.rounded_rectangle((cx - sw, 698 * scale, cx + sw, 868 * scale), radius=int(36 * scale), fill=SOCKET)
    for i, yy in enumerate((742, 786, 830)):
        d.line([(cx - sw * 0.82, yy * scale), (cx + sw * 0.82, yy * scale)], fill=(150, 88, 50, 255), width=max(2, int(10 * scale)))
    # bulb glass
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BULB)
    hi = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    hr = int(r * 0.55)
    hd.ellipse((cx - r * 0.42 - hr, cy - r * 0.38 - hr, cx - r * 0.42 + hr, cy - r * 0.38 + hr), fill=BULB_HI)
    hi = hi.filter(ImageFilter.GaussianBlur(int(30 * scale)))
    img = Image.alpha_composite(img, hi)
    # filament
    d = ImageDraw.Draw(img)
    fw = max(2, int(20 * scale))
    # support wires + zigzag filament (reads as a coil, not a letter)
    ww = max(2, int(15 * scale))
    d.line([(cx - 58 * scale, cy + 96 * scale), (cx - 58 * scale, cy - 26 * scale)], fill=FILAMENT, width=ww)
    d.line([(cx + 58 * scale, cy + 96 * scale), (cx + 58 * scale, cy - 26 * scale)], fill=FILAMENT, width=ww)
    seg = [-6, -52, 10, -64, 10, -52, -6]
    x0, x1 = cx - 58 * scale, cx + 58 * scale
    step = (x1 - x0) / (len(seg) - 1)
    pts = [(x0 + i * step, cy + v * scale) for i, v in enumerate(seg)]
    d.line(pts, fill=FILAMENT, width=max(2, int(24 * scale)), joint='curve')
    return img


def save(img, size, path):
    img.resize((size, size), Image.LANCZOS).convert('RGB').save(path, 'PNG', optimize=True)
    print(path)


base = draw_symbol(1.0)
save(base, 512, 'icons/icon-512.png')
save(base, 192, 'icons/icon-192.png')
save(base, 180, 'icons/apple-touch-icon-180.png')

# maskable: content inside 80% safe zone
inner = draw_symbol(0.66)
canvas = Image.new('RGBA', (S, S), BG)
# re-center the shrunken symbol
canvas.paste(inner, (0, int(-S * 0.06)), inner)
save(canvas, 512, 'icons/icon-512-maskable.png')