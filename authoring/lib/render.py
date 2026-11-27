"""Headless-Chrome rendering helpers (Playwright, using the installed Chrome)."""
from __future__ import annotations

import base64
from pathlib import Path

from playwright.sync_api import sync_playwright


def data_uri(path: str | Path) -> str:
    p = Path(path)
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "svg": "image/svg+xml"}[p.suffix[1:].lower()]
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


class Renderer:
    def __enter__(self):
        self._p = sync_playwright().start()
        try:
            self.browser = self._p.chromium.launch(channel="chrome")
        except Exception:
            self.browser = self._p.chromium.launch(channel="msedge")
        return self

    def __exit__(self, *exc):
        self.browser.close()
        self._p.stop()

    def html_to_png(self, html: str, out: str | Path, width: int, height: int, scale: float = 1.0):
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        page = self.browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        page.set_content(html, wait_until="load")
        page.wait_for_timeout(150)
        page.screenshot(path=str(out))
        page.close()

    def cell_shots(self, html_file: str | Path, tag_to_out: dict[str, Path], width: int = 1400, scale: float = 1.5):
        """Screenshot notebook cells (from an nbconvert lab-template HTML) by tag."""
        page = self.browser.new_page(viewport={"width": width, "height": 900}, device_scale_factor=scale)
        page.goto(Path(html_file).resolve().as_uri(), wait_until="load")
        page.add_style_tag(content="""
            body { background: #ffffff !important; }
            .jp-Cell { margin: 0 !important; padding: 10px 14px !important; }
            .jp-OutputArea-output pre { white-space: pre-wrap !important; }
            .jp-InputPrompt, .jp-OutputPrompt { min-width: 64px !important; }
        """)
        page.wait_for_timeout(300)
        missing = []
        for tag, out in tag_to_out.items():
            loc = page.locator(f".jp-Cell.celltag_{tag}")
            if loc.count() == 0:
                missing.append(tag)
                continue
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            # Shrink the cell to the width of its widest line of text, so the
            # screenshot has no empty space on the right and can be scaled up.
            loc.first.evaluate("""el => {
                const left = el.getBoundingClientRect().left;
                let right = 0;
                el.querySelectorAll('pre').forEach(p => {
                    const r = document.createRange(); r.selectNodeContents(p);
                    for (const b of r.getClientRects()) right = Math.max(right, b.right - left);
                });
                el.style.width = Math.min(Math.max(720, right + 36), 1360) + 'px';
            }""")
            loc.first.screenshot(path=str(out))
            # Also save the code part and the output part separately, so the video can
            # show a tall cell in two readable halves.
            out = Path(out)
            for part, sel in (("in", ".jp-Cell-inputWrapper"), ("out", ".jp-Cell-outputWrapper")):
                sub = loc.first.locator(sel)
                if sub.count() and sub.first.bounding_box() and sub.first.bounding_box()["height"] > 8:
                    sub.first.screenshot(path=str(out.with_name(f"{out.stem}__{part}.png")))
        page.close()
        if missing:
            raise RuntimeError(f"cells not found for tags: {missing}")
