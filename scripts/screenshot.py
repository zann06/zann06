"""Render local preview screenshots with Playwright.

Set CHROME to a browser executable, or leave it as None to use the Chromium
that Playwright downloads (`python -m playwright install chromium`).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROME = os.environ.get(
    "CHROME_PATH",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
)
if CHROME and not Path(CHROME).exists():
    CHROME = None


def main() -> None:
    out = Path("assets/preview")
    out.mkdir(parents=True, exist_ok=True)
    url = (Path("preview.html").resolve()).as_uri()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True)
        page = browser.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=1)
        page.goto(url, wait_until="networkidle")
        # Freeze CSS animations so screenshots are deterministic.
        page.add_style_tag(content="*{animation-play-state:paused!important}")
        page.screenshot(path=str(out / "desktop-full.png"), full_page=True)
        for name in sys.argv[1:]:
            loc = page.locator(f'picture:has(img[src="assets/{name}.svg"])')
            if loc.count():
                loc.first.screenshot(path=str(out / f"{name}-desktop.png"))
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(300)
        page.screenshot(path=str(out / "mobile-full.png"), full_page=True)
        for name in sys.argv[1:]:
            loc = page.locator(f'picture:has(source[srcset="assets/{name}-mobile.svg"])')
            if loc.count():
                loc.first.screenshot(path=str(out / f"{name}-mobile.png"))
        browser.close()
    print("screenshots in", out)


if __name__ == "__main__":
    main()
