"""Scroll the chat list and collect contact names plus last-message previews.

We read the previews already shown in the list rows rather than opening each chat.
That is much faster and far less fragile than navigating into every conversation.
"""

from __future__ import annotations

# JS run in the page: read every chat row currently rendered in the list pane.
# Returns [{name, preview, isGroup}] and the pane's scroll position so the caller
# can decide when scrolling has reached the bottom.
_READ_ROWS_JS = r"""
() => {
  const pane = document.querySelector('#pane-side')
    || document.querySelector('div[aria-label="Chat list"]');
  if (!pane) return { rows: [], scrollTop: 0, scrollHeight: 0, clientHeight: 0 };
  // Current WhatsApp Web renders chats as role="row"; fall back to role="listitem".
  let items = pane.querySelectorAll('div[role="row"]');
  if (!items.length) items = pane.querySelectorAll('div[role="listitem"]');
  const rows = [];
  items.forEach((it) => {
    // The name is the first title span in the row; the last title span (if any) is the
    // last-message preview that WhatsApp already shows in the list.
    const titleSpans = it.querySelectorAll('span[title]');
    if (!titleSpans.length) return;
    const name = (titleSpans[0].getAttribute('title') || titleSpans[0].textContent || '').trim();
    if (!name) return;
    let preview = '';
    if (titleSpans.length > 1) {
      const last = titleSpans[titleSpans.length - 1];
      preview = (last.getAttribute('title') || last.textContent || '').trim();
    }
    const isGroup = !!it.querySelector('[data-icon="default-group"], [aria-label*="group" i]');
    rows.push({ name, preview, isGroup });
  });
  return {
    rows,
    scrollTop: pane.scrollTop,
    scrollHeight: pane.scrollHeight,
    clientHeight: pane.clientHeight,
  };
}
"""

_SCROLL_JS = r"""
(dy) => {
  const pane = document.querySelector('#pane-side')
    || document.querySelector('div[aria-label="Chat list"]');
  if (pane) pane.scrollTop = pane.scrollTop + dy;
}
"""


def collect_chats(page, limit: int | None = None, skip_groups: bool = False, on_progress=None):
    """Return an ordered list of {name, preview, is_group} dicts.

    Scrolls the list pane until no new contacts appear or ``limit`` is reached.
    ``on_progress`` is an optional callback taking the running count.
    """
    seen = {}
    order = []
    stable_rounds = 0

    while True:
        data = page.evaluate(_READ_ROWS_JS)
        for row in data["rows"]:
            if skip_groups and row.get("isGroup"):
                continue
            name = row["name"]
            if name not in seen:
                seen[name] = {
                    "name": name,
                    "preview": row.get("preview", ""),
                    "is_group": bool(row.get("isGroup")),
                }
                order.append(name)
                if on_progress:
                    on_progress(len(order))
            elif not seen[name]["preview"] and row.get("preview"):
                seen[name]["preview"] = row["preview"]

        if limit and len(order) >= limit:
            break

        before = data["scrollTop"]
        page.evaluate(_SCROLL_JS, max(300, data["clientHeight"] - 100))
        page.wait_for_timeout(450)
        after = page.evaluate(_READ_ROWS_JS)["scrollTop"]

        at_bottom = (data["scrollTop"] + data["clientHeight"]) >= (data["scrollHeight"] - 5)
        if after == before or at_bottom:
            stable_rounds += 1
            if stable_rounds >= 2:
                break
        else:
            stable_rounds = 0

    result = [seen[n] for n in order]
    return result[:limit] if limit else result
