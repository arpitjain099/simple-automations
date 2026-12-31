"""Open a chat by name and send one message. Verifies the right chat opened first."""

from __future__ import annotations

from wa_newyear import selectors
from wa_newyear.browser import first_visible

_OPEN_TITLE_JS = r"""
() => {
  const main = document.querySelector('#main') || document.body;
  const h = main.querySelector('header');
  if (!h) return '';
  const t = h.querySelector('span[title]');
  return t ? (t.getAttribute('title') || t.textContent || '').trim() : '';
}
"""


def _normalize(s: str) -> str:
    return "".join(ch for ch in (s or "").lower() if ch.isalnum())


def _type_multiline(page, text: str):
    """Type text, using Shift+Enter for newlines so Enter stays reserved for sending."""
    parts = text.split("\n")
    for i, part in enumerate(parts):
        if i:
            page.keyboard.press("Shift+Enter")
        if part:
            page.keyboard.type(part)


def send_message(page, name: str, message: str, dry_run: bool = False, settle_ms: int = 800):
    """Find ``name`` via search, confirm the opened chat matches, then send ``message``.

    Returns the title of the chat actually opened. Raises if no matching chat opens,
    so a failed search can never send to whatever chat happened to be open before.
    """
    if not message.strip():
        raise ValueError("empty message")

    search = first_visible(page, selectors.SEARCH_BOX, timeout=10_000)
    search.click()
    page.keyboard.press("ControlOrMeta+A")
    page.keyboard.press("Backspace")
    page.wait_for_timeout(200)
    page.keyboard.type(name)
    page.wait_for_timeout(settle_ms)

    # Enter opens the top search result.
    page.keyboard.press("Enter")

    # The composer must appear, or no chat opened.
    try:
        box = first_visible(page, selectors.MESSAGE_BOX, timeout=6_000)
    except LookupError as exc:
        raise RuntimeError(f"no chat opened for {name!r} (not found or not searchable)") from exc

    # Confirm the open chat is the one we meant, so we never send to the wrong person.
    opened = page.evaluate(_OPEN_TITLE_JS)
    if _normalize(name) and _normalize(name) not in _normalize(opened) \
            and _normalize(opened) not in _normalize(name):
        raise RuntimeError(f"opened chat {opened!r} does not match target {name!r}; skipped")

    box.click()
    page.wait_for_timeout(150)
    _type_multiline(page, message)
    page.wait_for_timeout(150)

    if dry_run:
        # Clear what we typed so a dry run leaves no trace.
        page.keyboard.press("ControlOrMeta+A")
        page.keyboard.press("Backspace")
        return opened or name

    page.keyboard.press("Enter")
    page.wait_for_timeout(settle_ms)
    return opened or name
