"""One Egg, One Legendary Breakfast.

Renders a deterministic 1024x1024 PNG of a single fried egg plated like a
crown jewel: crispy-edged white, glossy deep-gold yolk, herbs, buttered
toast and cherry tomato on a warm cream plate. Drawn at 2x and downsampled
for smooth edges; running twice gives byte-identical output.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersample factor
W = 1024 * S
H = 1024 * S
OUT = "/output/entry.png"

# Deterministic randomness for the organic egg-white edge and garnish.
RNG = random.Random(20261205)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def radial_glow(size, inner, outer):
    """Square RGBA image with a radial gradient from inner to outer.

    Built small (256px) and scaled up: identical look, far faster than
    looping over every pixel of a large canvas.
    """
    small = 256
    g = Image.new("RGBA", (small, small), (0, 0, 0, 0))
    px = g.load()
    cx = cy = small / 2
    for y in range(small):
        for x in range(small):
            dist = math.hypot(x - cx, y - cy) / (small / 2)
            if dist >= 1:
                continue
            c = lerp(inner, outer, dist)
            px[x, y] = (c[0], c[1], c[2], int(255 * (1 - dist)))
    return g.resize((size, size), Image.BICUBIC)


def wavy_blob(cx, cy, r_base, wobble, n=48):
    pts = []
    for i in range(n):
        ang = 2 * math.pi * i / n
        r = r_base * (1 + wobble * math.sin(3 * ang + 0.7)
                      + 0.5 * wobble * math.sin(7 * ang + 2.1))
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def main():
    img = Image.new("RGB", (W, H), (38, 26, 18))
    d = ImageDraw.Draw(img, "RGBA")

    # Warm backdrop: vertical gradient, dark walnut to soft ember glow.
    for y in range(H):
        t = y / H
        c = lerp((24, 16, 10), (72, 44, 24), t)
        d.line([(0, y), (W, y)], fill=c)

    # Soft golden spotlight behind the plate.
    glow = radial_glow(1500, (255, 190, 90), (255, 150, 50))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img.paste(glow, (W // 2 - 750, H // 2 - 800), glow)
    d = ImageDraw.Draw(img, "RGBA")

    # Table line and soft plate shadow.
    d.ellipse([W // 2 - 700, H // 2 + 330, W // 2 + 700, H // 2 + 560],
              fill=(0, 0, 0, 90))
    d = ImageDraw.Draw(img, "RGBA")

    # Plate: cream disc with a darker rim ring and inner shading.
    cx, cy = W // 2, H // 2 + 40
    plate_r = 640
    d.ellipse([cx - plate_r, cy - plate_r, cx + plate_r, cy + plate_r],
              fill=(247, 240, 222))
    d.ellipse([cx - plate_r + 26, cy - plate_r + 26,
               cx + plate_r - 26, cy + plate_r - 26],
              outline=(214, 196, 168), width=10)
    d.ellipse([cx - plate_r + 90, cy - plate_r + 90,
               cx + plate_r - 90, cy + plate_r - 90],
              outline=(232, 219, 196), width=6)
    # Gentle top-light on the plate.
    sheen = radial_glow(1100, (255, 255, 255), (255, 255, 255))
    sheen = sheen.filter(ImageFilter.GaussianBlur(90))
    sheen.putalpha(sheen.split()[3].point(lambda a: a // 6))
    img.paste(sheen, (cx - 550, cy - 620), sheen)
    d = ImageDraw.Draw(img, "RGBA")

    # --- Toast triangles, bottom right of the plate ---
    for dx, dy, rot in ((300, 250, -18), (430, 120, 12)):
        toast = Image.new("RGBA", (520, 520), (0, 0, 0, 0))
        td = ImageDraw.Draw(toast)
        td.rounded_rectangle([30, 30, 490, 490], radius=60,
                             fill=(214, 158, 74), outline=(150, 96, 34),
                             width=10)
        td.rounded_rectangle([60, 60, 460, 460], radius=46,
                             fill=(238, 196, 116))
        # Butter sheen on the toast.
        td.ellipse([120, 110, 380, 260], fill=(255, 228, 150, 160))
        toast = toast.rotate(rot, resample=Image.BICUBIC, expand=True)
        img.paste(toast, (cx + dx - 260, cy + dy - 260), toast)
    d = ImageDraw.Draw(img, "RGBA")

    # --- Cherry tomato halves, left of the plate ---
    for tx, ty in ((cx - 470, cy + 210), (cx - 330, cy + 330)):
        d.ellipse([tx - 62, ty - 62, tx + 62, ty + 62], fill=(198, 52, 32))
        d.ellipse([tx - 46, ty - 46, tx + 46, ty + 46], fill=(226, 84, 52))
        d.ellipse([tx - 20, ty - 24, tx + 24, ty + 24], fill=(244, 120, 84))
        d.ellipse([tx - 34, ty - 34, tx - 6, ty - 8], fill=(255, 190, 160))

    # --- The egg: wavy white, golden yolk ---
    ex, ey = cx - 60, cy - 90
    white_pts = wavy_blob(ex, ey, 330, 0.10)
    d.polygon(white_pts, fill=(255, 252, 244))
    # Crisped golden edge: a slightly larger wavy outline in amber.
    edge_pts = wavy_blob(ex, ey, 336, 0.10)
    d.line(edge_pts + [edge_pts[0]], fill=(232, 178, 92), width=14)
    # Soft shadow under the white for lift.
    d.polygon(white_pts, outline=(214, 196, 168), width=4)

    # Yolk: layered radial gold with a bright highlight.
    yolk_r = 168
    for r in range(yolk_r, 0, -6):
        t = 1 - r / yolk_r
        c = lerp((255, 214, 90), (232, 128, 20), t)
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=c)
    d.ellipse([ex - 62, ey - 72, ex + 18, ey + 6], fill=(255, 240, 170))
    d.ellipse([ex - 40, ey - 46, ex + 8, ey - 2], fill=(255, 250, 210))
    # Thin gold ring where yolk meets white: the glossy "crown" edge.
    d.ellipse([ex - yolk_r - 4, ey - yolk_r - 4,
               ex + yolk_r + 4, ey + yolk_r + 4],
              outline=(255, 196, 70), width=8)

    # --- Garnish: chives, paprika, pepper ---
    for _ in range(46):
        gx = ex + RNG.randint(-300, 300)
        gy = ey + RNG.randint(-280, 280)
        if math.hypot(gx - ex, gy - ey) > 320 or math.hypot(gx - ex, gy - ey) < 180:
            continue
        d.line([(gx, gy), (gx + RNG.randint(8, 22), gy + RNG.randint(-6, 10))],
               fill=(46, 128, 52), width=7)
    for _ in range(60):
        gx = ex + RNG.randint(-300, 300)
        gy = ey + RNG.randint(-280, 280)
        if math.hypot(gx - ex, gy - ey) > 320:
            continue
        d.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=(178, 52, 28))
    for _ in range(40):
        gx = ex + RNG.randint(-300, 300)
        gy = ey + RNG.randint(-280, 280)
        if math.hypot(gx - ex, gy - ey) > 320:
            continue
        d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=(40, 30, 20))

    # Parsley sprig on the plate rim.
    for i, ang in enumerate((200, 230, 260)):
        a = math.radians(ang)
        x0, y0 = cx + 430, cy - 330
        x1 = x0 + 90 * math.cos(a)
        y1 = y0 + 90 * math.sin(a)
        d.line([(x0, y0), (x1, y1)], fill=(38, 110, 44), width=8)
        d.ellipse([x1 - 22, y1 - 22, x1 + 22, y1 + 22], fill=(52, 138, 58))

    # --- Steam wisps above the egg ---
    # Built as a blurred alpha mask over a solid-white layer: blurring an
    # RGBA layer directly mixes its RGB toward black at the fringes and
    # leaves dark smudges on the plate. A white layer masked by the blur
    # only ever lightens.
    steam_mask = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(steam_mask)
    for sx in (ex - 130, ex, ex + 130):
        pts = []
        for i in range(40):
            t = i / 39
            pts.append((sx + 34 * math.sin(t * 5.2 + sx),
                        ey - 260 - t * 330))
        sd.line(pts, fill=110, width=16)
    steam_mask = steam_mask.filter(ImageFilter.GaussianBlur(14))
    white = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    img.paste(white, (0, 0), steam_mask)
    d = ImageDraw.Draw(img, "RGBA")

    # --- Caption: small, elegant, top and bottom ---
    try:
        font_big = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 72)
        font_small = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 44)
    except OSError:
        font_big = ImageFont.load_default()
        font_small = ImageFont.load_default()

    def centred(y, text, font, fill):
        box = d.textbbox((0, 0), text, font=font)
        w = box[2] - box[0]
        d.text((W // 2 - w // 2, y), text, font=font, fill=fill)

    centred(84, "ONE EGG", font_big, (255, 226, 160))
    centred(184, "one legendary breakfast", font_small, (232, 205, 170))

    # Downsample to 1024x1024 and save deterministically.
    img = img.resize((1024, 1024), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
