#!/usr/bin/env python3
"""Render lightweight gallery previews and the social card from desktop captures.

Development-only requirements: Pillow and DejaVu Sans fonts.
"""
import json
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
x, y = 56 * SCALE, 90 * SCALE
canvas.paste(logo, (x, y), logo)
text((56, 200), 'A minimal,', 42, bold=True)
text((56, 255), 'agent-ready', 42, bold=True)
text((56, 310), 'Linux desktop.', 42, bold=True)
release = json.loads((ROOT / 'docs/release.json').read_text())
version = release['version'].removesuffix('.0')
text((56, 402), f"{version} {release['codename']} · Debian 13", 24, '#b7d7f1')
text((56, 520), 'erd.sh', 18, '#a2a8ad')

captures = ('desktop', 'live-window-overview', 'desktop-menu', 'settings')
tile_width, tile_height = 344, 215
gap = 14
for index, name in enumerate(captures):
    with Image.open(ROOT / 'docs/assets' / (name + '.png')) as shot:
        tile = shot.copy()
        tile.thumbnail((tile_width * SCALE, tile_height * SCALE), Image.Resampling.LANCZOS)
        row, column = divmod(index, 2)
        x = (450 + column * (tile_width + gap)) * SCALE
        y = (93 + row * (tile_height + gap)) * SCALE
        canvas.paste(tile, (x, y))
        draw.rectangle((x, y, x + tile.width - 1, y + tile.height - 1), outline='#455361', width=SCALE)

        shot.thumbnail((480, 480), Image.Resampling.LANCZOS)
        shot.save(ROOT / 'docs/assets' / (name + '.webp'), quality=82, method=6)

canvas.resize((1200, 630), Image.Resampling.LANCZOS).save(ROOT / 'docs/assets/og-image.png', optimize=True)
