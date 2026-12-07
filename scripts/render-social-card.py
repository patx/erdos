#!/usr/bin/env python3
"""Render lightweight gallery previews and the social card from desktop captures.

Development-only requirements: Pillow and DejaVu Sans fonts.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SCALE = 2
canvas = Image.new('RGB', (1200 * SCALE, 630 * SCALE), '#000000')
draw = ImageDraw.Draw(canvas)
fonts = Path('/usr/share/fonts/truetype/dejavu')

def text(position, value, size, color='#ffffff', bold=False):
    font = ImageFont.truetype(str(fonts / ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')), size * SCALE)
    draw.text(tuple(int(v * SCALE) for v in position), value, font=font, fill=color, anchor='lt')

logo = Image.open(ROOT / 'docs/assets/erdos-logo.png').convert('RGBA')
logo.thumbnail((250 * SCALE, 70 * SCALE), Image.Resampling.LANCZOS)
x, y = 64 * SCALE, 55 * SCALE
canvas.paste(logo, (x, y), logo)
text((64, 184), 'A minimal', 44, bold=True)
text((64, 244), 'Linux desktop.', 44, bold=True)
text((64, 338), 'Debian + Wayland', 24, '#b7d7f1')
text((64, 550), 'erd.sh', 18, '#a2a8ad')
shot = Image.open(ROOT / 'docs/assets/desktop.png').convert('RGB')
shot = shot.resize((590 * SCALE, round(590 * shot.height / shot.width) * SCALE), Image.Resampling.LANCZOS)
x, y = 555 * SCALE, 158 * SCALE
canvas.paste(shot, (x, y))
draw.rectangle((x, y, x + shot.width, y + shot.height), outline='#42474b', width=SCALE)
canvas.resize((1200, 630), Image.Resampling.LANCZOS).save(ROOT / 'docs/assets/og-image.png', optimize=True)

# Keep full desktop captures available when a visitor opens a preview.
for name in ('bison-wallpaper', 'desktop', 'desktop-menu', 'live-window-overview', 'settings'):
    with Image.open(ROOT / 'docs/assets' / (name + '.png')) as shot:
        width = 800 if name == 'bison-wallpaper' else 480
        shot.thumbnail((width, width), Image.Resampling.LANCZOS)
        shot.save(ROOT / 'docs/assets' / (name + '.webp'), quality=82, method=6)
