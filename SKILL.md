---
name: whatsapp-new-year
description: >-
  Draft personalized Happy New Year (or any festive) messages for the user's WhatsApp
  contacts, write them to an Excel file for the user to review, and after the user
  approves, send the approved messages through WhatsApp Web. Use when the user wants to
  wish their WhatsApp contacts, send New Year greetings, or bulk-draft personal WhatsApp
  messages with a review step. Works on macOS and Windows. Never sends without approval.
---

# WhatsApp New Year wishes

This skill drives **web.whatsapp.com** in a real browser to draft and (after the user
approves) send personalized greetings. It works on any machine with Python and Chromium,
and it installs what it needs. The hard rule: **nothing is sent until the user reviews
the spreadsheet and says to send.**

## When to use

The user wants to wish their WhatsApp contacts a happy new year (or any occasion), asks
to draft messages to many contacts with a chance to review first, or mentions this repo.

## The flow (follow in order)

### 1. Get the tool onto the machine and set it up

The tool is the `wa_newyear` package in the `simple-automations` repo.

- If you are running inside a clone of `simple-automations`, use it in place.
- Otherwise clone it into a working directory the user can keep:
  ```sh
  git clone https://github.com/arpitjain099/simple-automations.git
  cd simple-automations
  ```
- Run setup. It creates a local `.venv`, installs dependencies, and downloads the
  Chromium that Playwright drives. Pick the script for the OS:
  - macOS / Linux: `./scripts/setup.sh`
  - Windows (PowerShell): `powershell -ExecutionPolicy Bypass -File scripts\setup.ps1`

  If neither Python 3.9+ nor `uv` is present, tell the user to install Python from
  python.org (or `brew install uv` on macOS) and run setup again. Do not try to install
  system Python silently.

### 2. Log the user in (one time)

Run the login command and tell the user to scan the QR code with their phone:
- macOS / Linux: `./wa login`
- Windows: `wa.cmd login`

The session is saved in `~/.wa_newyear/profile`, so this is only needed once per machine.
A browser window must be visible for this step. Wait for it to print "Logged in".

### 3. Draft the messages

Run prepare. Start with a small `--limit` so the user can sanity-check before doing the
whole list:
- `./wa prepare --limit 30 --out wishes.xlsx`

Options worth knowing: `--limit N`, `--skip-groups`, `--greeting-year YYYY`, and
`--ai "CMD"` to draft each message with any AI CLI the user has (for example
`--ai "claude -p"`). If the user wants you (the assistant) to write the messages instead
of the templates, you can read the drafted `wishes.xlsx`, rewrite the `message` column
yourself, and save it back; that is a fine substitute for `--ai`.

### 4. Hand the spreadsheet to the user to review (REQUIRED, do not skip)

Tell the user to open `wishes.xlsx`, edit the `message` column however they like, and set
the `send` column to `yes` on exactly the contacts they want to message. Make it explicit
that only rows with `send = yes` will be sent, and that nothing goes out until they say so.
**Wait for the user to confirm they have reviewed and approved before step 5.**

### 5. Send the approved rows

Only after the user explicitly approves:
- First offer a dry run so they can watch it open the right chats without sending:
  `./wa send --in wishes.xlsx --dry-run`
- Then the real send: `./wa send --in wishes.xlsx`

The tool spaces messages out with a randomized delay and writes `sent` / `failed` back
into the `status` column. Report the final counts to the user and point out any failures.

## Rules

- Never run `send` without a real review in step 4. If in doubt, ask.
- This is for the user's own contacts and personal greetings, not bulk marketing. If the
  user asks to blast identical ads to strangers, decline and explain it is spam and risks
  a ban.
- Keep the randomized delay and the review step. Do not add flags to bypass them.
- WhatsApp Web's HTML changes without notice. If a step breaks, the selectors are all in
  `wa_newyear/selectors.py`; that is the file to fix.
