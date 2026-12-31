# whatsapp-new-year

Draft personalized New Year wishes for your WhatsApp contacts, review them in a
spreadsheet, then send the ones you approve. Nothing is ever sent automatically.

It drives **web.whatsapp.com** in a real browser, so it works the same on macOS,
Windows and Linux. If you can open WhatsApp Web, this works.

- **Review before send.** `prepare` writes an Excel file. You edit it. `send` only
  touches rows you marked `yes`.
- **Personalized, not copy-paste.** Messages vary per contact and use the contact's
  name, so they read like you wrote them one by one (which is the whole point).
- **Works with any AI, or none.** Offline templates by default. Or pipe each message
  through any LLM CLI you already have (Claude, `llm`, `ollama`, `openai`...).
- **Your account, your machine.** The browser session stays local in a profile folder.
  No server, no third party, no WhatsApp API keys.

---

## Demo

[![Watch the demo](promo/thumbnail.png)](promo/simple-automations-promo.mp4)

A 30-second look at the prepare, review, send loop. (Click to play.)

## Quick start

```bash
# 1. install
pip install -r requirements.txt
playwright install chromium

# 2. log in once (scan the QR with your phone)
python -m wa_newyear login

# 3. draft wishes into an Excel file (scrolls your whole chat list)
python -m wa_newyear prepare --limit 100 --out wishes.xlsx

# 4. open wishes.xlsx, edit the "message" column; every row defaults to send=yes,
#    change it to "no" for anyone you want to skip

# 5. send only the approved rows
python -m wa_newyear send --in wishes.xlsx
```

That is the whole loop: **login -> prepare -> review the Excel -> send.**

---

## How it works

1. **login** opens Chromium and loads web.whatsapp.com. You scan the QR once. The
   session is saved in a persistent profile (`~/.wa_newyear/profile`), so you do not
   scan again next time.
2. **prepare** scrolls the chat list from top to bottom, collecting each contact's
   display name and the last-message preview already shown in the list (no need to open
   every chat, which is faster and far less fragile). For each contact it drafts a
   greeting, then writes everything to an `.xlsx` with one row per contact.
3. **You review.** Open the spreadsheet. Rewrite any message you want. Set `send` to
   `yes` for the contacts you actually want to greet. Leave it blank to skip. This step
   is the safety valve, and it is manual on purpose.
4. **send** reads the spreadsheet back, and for every row where `send` is `yes` it types
   the contact's name into the WhatsApp search box, opens the first match, types the
   message, and presses enter. It waits a randomized delay between messages and writes
   the result (`sent`, `skipped`, or an error) back into the `status` column.

### Architecture

```
                        your phone (scan QR once)
                                 |
                                 v
  +----------------------------------------------------------+
  |  Chromium (Playwright)  --  persistent profile on disk    |
  |                 web.whatsapp.com                          |
  +----------------------------------------------------------+
        ^                    |                      ^
        |  scroll + read     | type + enter         |
        |                    |                      |
  +-----------+        +-----------+          +-----------+
  |  scrape   |        |   send    |          |  browser  |
  | chat list |        | approved  |          |  session  |
  +-----------+        +-----------+          +-----------+
        |                    ^
        v                    |
  +-----------+        +-----------+          +-----------------+
  | generate  |        |  review   |          |  generate (AI)  |
  | greetings |        | the Excel |          |  optional:      |
  +-----------+        |  (you)    |          |  pipe to any    |
        |              +-----------+          |  LLM CLI        |
        v                    ^                +-----------------+
  +---------------------------+---------+
  |            wishes.xlsx               |
  |  name | last_message | message |     |
  |  send | status | error           ... |
  +-------------------------------------+

   prepare  ===>  wishes.xlsx  ===>  (you edit)  ===>  send
```

Two commands, one file in between. `prepare` only reads WhatsApp and writes the file.
`send` only reads the file and writes WhatsApp. Neither does both, so you always get to
look before anything goes out.

---

## The Excel file

| column         | who fills it | meaning                                                |
| -------------- | ------------ | ------------------------------------------------------ |
| `name`         | prepare      | contact / group display name (used to find the chat)   |
| `last_message` | prepare      | last-message preview, for context when you review      |
| `message`      | prepare, you | the text that will be sent. **Edit this freely.**      |
| `send`         | you          | defaults to `yes`; change to `no` to skip that contact |
| `status`       | send         | `sent`, `skipped`, `failed`                            |
| `error`        | send         | the error text if a row failed                         |

Only `message` and `send` are yours to edit. The rest is bookkeeping.

---

## Using any AI for the wording

By default messages come from built-in templates that vary by contact, so you are not
sending the same sentence to everyone. To make them better, hand each one to an AI you
already have:

```bash
python -m wa_newyear prepare --ai "claude -p"
python -m wa_newyear prepare --ai "ollama run llama3"
python -m wa_newyear prepare --ai "llm"
```

The command is run once per contact. The tool pipes a short prompt (contact name and
last-message preview) to the command's stdin and uses whatever it prints on stdout as
the message. Any CLI that reads stdin and writes stdout works. No API key is stored by
this tool; whatever auth your AI CLI already uses is what it uses.

---

## Options

```
login                         open the browser and sign in (one time)
  --headful / --headless      show or hide the browser window (login defaults headful)

prepare                       draft wishes into a spreadsheet
  --out FILE                  output path (default wishes.xlsx)
  --limit N                   stop after N contacts (default: all found)
  --skip-groups               ignore group chats
  --ai "CMD"                  draft each message with an external AI CLI
  --greeting-year YYYY        year named in the wish (default: next year)

send                          send the approved rows
  --in FILE                   spreadsheet to read (default wishes.xlsx)
  --min-delay S               min seconds between messages (default 4)
  --max-delay S               max seconds between messages (default 9)
  --dry-run                   do everything except press enter

(login, prepare and send also accept:)
  --browser auto|chrome|msedge|bundled   which browser to drive. "auto" uses your
                              installed Chrome/Edge if found, else the bundled Chromium.
  --cdp URL                   attach to a Chrome you started with
                              --remote-debugging-port and reuse its logged-in session,
                              so you skip the QR scan entirely. Example:
                              open -a "Google Chrome" --args --remote-debugging-port=9222
                              then: ./wa prepare --cdp http://localhost:9222
```

---

## Being a good citizen (please read)

This sends messages from **your own** account to **your own** contacts, with your review
on every one. That is personal use. Keep it that way:

- It is not a bulk marketing blaster. Do not point it at people who did not give you
  their number, and do not use it to advertise.
- Vary your messages (the default does) and keep the volume human. Identical text sent
  to hundreds of strangers is what gets numbers banned, and it is spam.
- Automating WhatsApp is against WhatsApp's Terms of Service. For light personal use the
  practical risk is low, but the risk is yours. Space messages out, do not send to
  people you do not know, and stop if WhatsApp warns you.

The randomized delay and the mandatory review step are here on purpose. Do not remove
them to go faster.

---

## Troubleshooting

- **QR never appears / stuck on loading.** Re-run `login`. If it persists, delete
  `~/.wa_newyear/profile` and log in again.
- **A contact was not found when sending.** WhatsApp search matches on the display name.
  If the `name` in the sheet is ambiguous, edit it to something search finds uniquely.
- **Selectors broke after a WhatsApp update.** WhatsApp Web's HTML changes with no
  notice and has no stable hooks. Selectors live in one place, `wa_newyear/selectors.py`,
  with fallbacks. If a step stops working, that file is what to fix. PRs welcome.

---

## License

MIT. See [LICENSE](LICENSE).
