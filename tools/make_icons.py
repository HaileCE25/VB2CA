"""
Tạo icon PNG chất lượng cao cho PWA (chạy: python tools/make_icons.py).
Sử dụng alpha_composite + supersampling 4x để nét vẽ sắc nét, đồng bộ với icons/logo.svg.
"""
import math
import os
import shutil
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), '..', 'icons')
os.makedirs(OUT, exist_ok=True)


def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(len(c1)))


def draw_star(draw, cx, cy, r_outer, r_inner, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def make_icon(size):
    scale = 4
    S = size * scale
    u = S / 64.0

    # Gradient nền ngọc lục bảo (#34d399 -> #10b981 -> #047857)
    c_top = (52, 211, 153, 255)
    c_mid = (16, 185, 129, 255)
    c_bot = (4, 120, 87, 255)

    grad = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    px = grad.load()
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2.0 * (S - 1))
            if t < 0.52:
                col = lerp_color(c_top, c_mid, t / 0.52)
            else:
                col = lerp_color(c_mid, c_bot, (t - 0.52) / 0.48)
            px[x, y] = col

    mask = Image.new('L', (S, S), 0)
    md = ImageDraw.Draw(mask)
    pad = int(round(2 * u))
    rad = int(round(16 * u))
    md.rounded_rectangle([pad, pad, S - 1 - pad, S - 1 - pad], radius=rad, fill=255)
    img = Image.composite(grad, Image.new('RGBA', (S, S), (0, 0, 0, 0)), mask)

    # Layer trong suốt cho các hiệu ứng alpha blend
    overlay = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Ánh sáng nhẹ phía trên
    od.ellipse([int(-6 * u), int(-14 * u), int(70 * u), int(30 * u)], fill=(255, 255, 255, 34))

    # Viền sáng tinh tế
    od.rounded_rectangle(
        [int(3.2 * u), int(3.2 * u), S - 1 - int(3.2 * u), S - 1 - int(3.2 * u)],
        radius=int(14.8 * u),
        outline=(255, 255, 255, 70),
        width=max(2, int(1.4 * u))
    )

    # Khiên CAND (nền mờ alpha=38)
    shield_pts = [
        (32 * u, 10.5 * u),
        (49 * u, 16.8 * u),
        (49 * u, 31.2 * u),
        (46.8 * u, 40.2 * u),
        (40.6 * u, 47.6 * u),
        (32 * u, 53.2 * u),
        (23.4 * u, 47.6 * u),
        (17.2 * u, 40.2 * u),
        (15 * u, 31.2 * u),
        (15 * u, 16.8 * u),
    ]
    od.polygon(shield_pts, fill=(255, 255, 255, 42))
    img = Image.alpha_composite(img, overlay)
    # Cắt lại theo mask bo góc sau khi phủ ánh sáng
    img = Image.composite(img, Image.new('RGBA', (S, S), (0, 0, 0, 0)), mask)

    # Layer nét trắng & vàng sắc nét
    fg = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg)
    d.line(shield_pts + [shield_pts[0]], fill=(255, 255, 255, 255), width=max(2, int(2.2 * u)), joint='curve')

    # Ngôi sao vàng ở phía trên bên trong khiên
    draw_star(d, 32 * u, 21.3 * u, 6.2 * u, 2.65 * u, (253, 224, 71, 255))

    # Mũ cử nhân tri thức trắng
    cap_top = [
        (20.2 * u, 33.0 * u),
        (32 * u, 27.4 * u),
        (43.8 * u, 33.0 * u),
        (32 * u, 38.4 * u),
    ]
    d.polygon(cap_top, fill=(255, 255, 255, 255))

    cap_base = [
        (24.6 * u, 36.2 * u),
        (32 * u, 39.6 * u),
        (39.4 * u, 36.2 * u),
        (39.4 * u, 41.6 * u),
        (35.8 * u, 44.2 * u),
        (32 * u, 45.2 * u),
        (28.2 * u, 44.2 * u),
        (24.6 * u, 41.6 * u),
    ]
    d.polygon(cap_base, fill=(255, 255, 255, 238))

    # Tua mũ vàng
    d.line([(41.8 * u, 34.0 * u), (41.8 * u, 39.8 * u)], fill=(253, 224, 71, 255), width=max(2, int(1.8 * u)))
    r_dot = 1.5 * u
    d.ellipse([41.8 * u - r_dot, 40.6 * u - r_dot, 41.8 * u + r_dot, 40.6 * u + r_dot], fill=(253, 224, 71, 255))

    img = Image.alpha_composite(img, fg)
    return img.resize((size, size), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    for sz in [180, 192, 512]:
        icon = make_icon(sz)
        path = os.path.join(OUT, f'icon-{sz}.png')
        icon.save(path)
        print(f'Saved {path}')

    src = os.path.join(OUT, 'icon-180.png')
    dst = os.path.join(OUT, '..', 'apple-touch-icon.png')
    shutil.copy(src, dst)
    print('Saved apple-touch-icon.png')
