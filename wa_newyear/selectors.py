"""Every WhatsApp Web selector lives here, with fallbacks.

WhatsApp Web's HTML is obfuscated and changes without notice, and it has no stable
test hooks. When a step stops working after a WhatsApp update, this is the one file to
fix. Each entry is a list tried in order; the first that matches wins.
"""

# The left pane that holds the chat list. Its presence means we are logged in.
APP_READY = [
    "#pane-side",
    'div[aria-label="Chat list"]',
]

# The QR code shown before login.
QR_CODE = [
    'canvas[aria-label*="scan" i]',
    'div[data-ref] canvas',
    'canvas',
]

# The search box at the top of the chat list (a contenteditable, not an <input>).
SEARCH_BOX = [
    'div[contenteditable="true"][data-tab="3"]',
    'div[aria-label="Search input textbox"]',
    'div[title="Search input textbox"]',
    '#side div[contenteditable="true"]',
]

# A single chat row in the list.
CHAT_ROW = [
    '#pane-side div[role="listitem"]',
    'div[aria-label="Chat list"] div[role="listitem"]',
]

# The message composer inside an open chat.
MESSAGE_BOX = [
    'footer div[contenteditable="true"][data-tab="10"]',
    'footer div[contenteditable="true"]',
    'div[aria-label="Type a message"]',
    'div[aria-placeholder="Type a message"]',
]

WHATSAPP_URL = "https://web.whatsapp.com/"
