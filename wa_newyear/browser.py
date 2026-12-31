"""Browser session for WhatsApp Web, using a persistent profile so you scan the QR once."""

from __future__ import annotations

from pathlib import Path

from wa_newyear import selectors

PROFILE_DIR = Path.home() / ".wa_newyear" / "profile"


def first_visible(page, candidates, timeout=0):
    """Return a locator for the first selector in ``candidates`` that is present.

    If ``timeout`` > 0, wait up to that many ms for any of them to appear.
    Raises LookupError if none match.
    """
    if timeout:
        page.wait_for_timeout(0)  # yield once so the page can settle
    deadline = timeout
    step = 250
    waited = 0
    while True:
        for sel in candidates:
            loc = page.locator(sel).first
            try:
                if loc.count() > 0 and loc.is_visible():
                    return loc
            except Exception:
                continue
        if waited >= deadline:
            raise LookupError(
                "none of these selectors matched (WhatsApp Web may have changed; "
                "see wa_newyear/selectors.py):\n  " + "\n  ".join(candidates)
            )
        page.wait_for_timeout(step)
        waited += step


class Session:
    """Owns the Playwright lifecycle. Use as a context manager."""

    def __init__(self, headless: bool = True):
        self.headless = headless
        self._pw = None
        self.context = None
        self.page = None

    def __enter__(self) -> "Session":
        from playwright.sync_api import sync_playwright

        PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        self._pw = sync_playwright().start()
        self.context = self._pw.chromium.launch_persistent_context(
            str(PROFILE_DIR),
            headless=self.headless,
            viewport={"width": 1280, "height": 900},
            args=["--disable-blink-features=AutomationControlled"],
        )
        self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        return self

    def __exit__(self, *exc):
        try:
            if self.context:
                self.context.close()
        finally:
            if self._pw:
                self._pw.stop()

    def open_whatsapp(self):
        self.page.goto(selectors.WHATSAPP_URL, wait_until="domcontentloaded")

    def is_logged_in(self, timeout_ms: int = 2000) -> bool:
        try:
            first_visible(self.page, selectors.APP_READY, timeout=timeout_ms)
            return True
        except LookupError:
            return False

    def wait_until_logged_in(self, timeout_ms: int = 180_000):
        """Block until the chat list appears (user has scanned the QR)."""
        first_visible(self.page, selectors.APP_READY, timeout=timeout_ms)
