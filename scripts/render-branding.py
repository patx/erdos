#!/usr/bin/env python3
"""Render boot and web assets from the supplied ErdOS wordmark with Pillow."""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
source = Image.open(ROOT / 'branding/erdos-logo.png').convert('RGBA')
bounds = source.getchannel('A').getbbox()
if not bounds:
    raise ValueError('The ErdOS logo contains no visible pixels')
logo = source.crop(bounds)


def splash(width, height, path):
    canvas = Image.new('RGB', (width, height), 'black')
    mark = logo.copy()
    # Keep the wordmark above the existing boot menu at both resolutions.
    mark.thumbnail((round(width * .45), round(height * .20)), Image.Resampling.LANCZOS)
    canvas.paste(mark, ((width - mark.width) // 2, round(height * .145)), mark)
    canvas.save(path, optimize=True)


splash(640, 480, ROOT / 'config/bootloaders/syslinux_common/splash.png')
splash(800, 600, ROOT / 'config/bootloaders/grub-pc/splash.png')
splash(800, 600, ROOT / 'config/includes.chroot/usr/share/erdos/grub/boot.png')

logo.save(ROOT / 'docs/assets/erdos-logo.png', optimize=True)
# The circular symbol fits in the leftmost square of the cropped wordmark.
symbol = logo.crop((0, 0, logo.height, logo.height))
symbol.thumbnail((108, 108), Image.Resampling.LANCZOS)
icon = Image.new('RGBA', (128, 128))
ImageDraw.Draw(icon).rounded_rectangle((0, 0, 127, 127), radius=23, fill='black')
icon.alpha_composite(symbol, ((128 - symbol.width) // 2, (128 - symbol.height) // 2))
icon.resize((64, 64), Image.Resampling.LANCZOS).save(ROOT / 'docs/assets/favicon.png', optimize=True)
