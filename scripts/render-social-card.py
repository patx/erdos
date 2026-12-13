#!/usr/bin/env python3
"""Render the homepage link preview in a browser using the release artwork."""
import json
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
assets = ROOT / 'docs/assets'
release = json.loads((ROOT / 'docs/release.json').read_text())

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=which('google-chrome') or which('chromium'))
    page = browser.new_page(viewport={'width': 1200, 'height': 630})
    template = ROOT / 'scripts/social-card.html.in'
    page.goto(template.as_uri())
    page.set_content(template.read_text())
    page.locator('h1').evaluate(
        '(heading, title) => heading.textContent = title',
        f"{release['version'].removesuffix('.0')} {release['codename']}",
    )
    if not page.evaluate('Array.from(document.images).every(img => img.naturalWidth > 0)'):
        raise RuntimeError('Missing social card artwork')
    page.screenshot(path=assets / 'og-image.png')
    browser.close()
