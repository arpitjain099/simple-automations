"""Browser session for WhatsApp Web, using a persistent profile so you scan the QR once."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from wa_newyear import selectors

PROFILE_DIR = Path.home() / ".wa_newyear" / "profile"


def detect_channel():
    """Return a Playwright browser channel for the user's installed browser, or None.

    Prefers a real Chrome/Edge on the machine over Playwright's bundled Chromium, so the
    tool drives the same browser family the user already uses. None means "use bundled
    Chromium" (always present after setup).
    """
    if sys.platform == "darwin":
        apps = {
            "chrome": "/Applications/Google Chrome.app",
            "msedge": "/Applications/Microsoft Edge.app",
        }
        for channel, path in apps.items():
            if Path(path).exists():
                return channel
    elif os.name == "nt":
        candidates = {
            "chrome": [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            ],
            "msedge": [
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            ],
        }
        for channel, paths in candidates.items():
            if any(Path(p).exists() for p in paths):
                return channel
    return None

# WhatsApp Web checks the User-Agent and refuses anything it reads as an old or headless
# browser ("update Chrome or use Firefox..."). Playwright's headless Chromium reports a
# HeadlessChrome UA, so we override it with a normal desktop Chrome string. Harmless in
# headful mode, required in headless mode.
_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/161.0.0.0 Safari/537.36"
)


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

    def __init__(self, headless: bool = True, channel: str = "auto", cdp_url: str = None):
        # channel: "auto" uses the user's installed Chrome/Edge if found, else bundled
        # Chromium. Pass a specific channel ("chrome"/"msedge") or None to force bundled.
        # cdp_url: attach to an already-running Chrome (started with --remote-debugging-port)
        # and reuse its live session, so no QR scan is needed.
        self.headless = headless
        self.channel = channel
        self.cdp_url = cdp_url
        self._pw = None
        self._browser = None
        self._external = False
        self.context = None
        self.page = None

    def __enter__(self) -> "Session":
        from playwright.sync_api import sync_playwright

        self._pw = sync_playwright().start()

        if self.cdp_url:
            # Reuse the user's running Chrome and its logged-in WhatsApp session.
            self._browser = self._pw.chromium.connect_over_cdp(self.cdp_url)
            self._external = True
            self.context = self._browser.contexts[0] if self._browser.contexts else self._browser.new_context()
            self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
            return self

        PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        channel = detect_channel() if self.channel == "auto" else self.channel
        kwargs = dict(
            headless=self.headless,
            viewport={"width": 1280, "height": 900},
            user_agent=_USER_AGENT,
            args=["--disable-blink-features=AutomationControlled"],
        )
        try:
            self.context = self._pw.chromium.launch_persistent_context(
                str(PROFILE_DIR), channel=channel, **kwargs
            )
        except Exception:
            # The detected real browser may be missing or incompatible; fall back to the
            # bundled Chromium that setup installed, which is always present.
            self.context = self._pw.chromium.launch_persistent_context(str(PROFILE_DIR), **kwargs)
        self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        return self

    def __exit__(self, *exc):
        try:
            if self._external:
                # Attached to the user's own Chrome: disconnect, never close their tabs.
                if self._browser:
                    self._browser.close()
            elif self.context:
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
