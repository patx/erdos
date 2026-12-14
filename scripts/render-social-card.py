#!/usr/bin/env python3
"""Render the homepage link preview in a browser using the homepage branding."""
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
assets = ROOT / 'docs/assets'

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=which('google-chrome') or which('chromium'))
    page = browser.new_page(viewport={'width': 1200, 'height': 630})
    template = ROOT / 'scripts/social-card.html.in'
    page.goto(template.as_uri())
    page.set_content(template.read_text())
    if not page.evaluate("""async () => (await document.fonts.load('36px "Space Grotesk"')).length"""):
        raise RuntimeError("Missing social card font")
    if not page.evaluate('Array.from(document.images).every(img => img.naturalWidth > 0)'):
        raise RuntimeError('Missing social card artwork')
    page.screenshot(path=assets / 'og-image.png')
    browser.close()
