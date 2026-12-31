# Reddit posts for simple-automations (wa_newyear)

Post manually. Reddit dislikes marketing, so each one leads with the thing itself and a
real caveat, not a pitch. Read each subreddit's rules first: many require a flair, allow
self-promo only on certain days, or want the link in a comment rather than the body.

Reusable first comment (or body link) for any of them:

> Repo (MIT): https://github.com/arpitjain099/simple-automations
> 30s demo: https://youtu.be/WlyhNQkA1C8

Honest caveat to keep in every version (Reddit will raise it otherwise, so say it first):
automating WhatsApp is against WhatsApp's Terms of Service. This is built for light,
personal use on your own contacts with a manual review step, not bulk messaging. Keep the
volume human.

---

## r/automation (primary)

**Title:** I built an open-source tool that drafts WhatsApp New Year wishes into a spreadsheet, so I can review every one before it sends

**Body:**

It is New Year's Eve and I wanted to wish a few hundred contacts without either copy
pasting the same line to everyone or blasting a broadcast. So I built a small tool.

How it works:
- `prepare` scrolls your WhatsApp chat list, drafts a personal message for each contact,
  and writes everything to an Excel file.
- You open the file, fix any wording, and set `send` to no for anyone you want to skip
  (it defaults to yes).
- `send` sends only the approved rows, one at a time, with a randomized pause between.

The one rule it is built around: review first, send second. Nothing goes out until you
have looked at the sheet. It runs on your own machine and drives web.whatsapp.com, so it
works the same on macOS, Windows and Linux. Messages can be drafted by templates (offline)
or piped through any AI CLI you already have.

Caveat up front: automating WhatsApp is against their ToS. I built this for personal use
on my own contacts with a manual review gate, not for bulk outreach. Keep it human.

Open source, MIT. Feedback and PRs welcome, especially on making the selectors less
fragile when WhatsApp Web changes its HTML.

---

## r/selfhosted

**Title:** A local-first tool to draft and send personalized WhatsApp messages, with a review step. No server, no API keys.

**Body:**

Everything runs on your machine. No backend, no third party, no WhatsApp Business API. It
drives web.whatsapp.com in a local browser profile, so your session never leaves your
computer. It drafts a message per contact into an Excel file, you review and approve, and
only then does it send the approved rows.

Works with any AI for the wording (including a local model via Ollama) or none at all.
Cross-platform, MIT licensed. ToS caveat: WhatsApp automation is against their terms, so
this is for personal use with a human in the loop, not bulk messaging.

---

## r/LocalLLaMA

**Title:** Weekend project: WhatsApp message drafter where the wording is pluggable to any LLM (local included), with a manual review gate

**Body:**

Small open-source tool that drafts a message for each of your WhatsApp contacts into a
spreadsheet for you to review before anything sends. The wording step is model-agnostic:
by default it uses offline templates, or you pass `--ai "ollama run llama3"` (or any CLI
that reads stdin and writes stdout) and it pipes each contact's context through that.

No keys stored by the tool; it uses whatever your AI CLI already uses. Runs locally, MIT.
Honest note: automating WhatsApp is against ToS, so this is for personal use with review,
not blasting.

---

## r/SideProject or r/IMadeThis

**Title:** I shipped a tiny open-source tool on New Year's Eve: draft WhatsApp wishes, review them in Excel, send only what you approve

**Body:**

Wanted to wish my contacts without spamming, so I spent a couple of hours tonight building
this. It reads your chat list, drafts a personal message per person into an Excel file, you
edit and tick who to send to, and it sends only those, one at a time. Review first, send
second is the whole idea.

Cross-platform, works with any AI or none, MIT licensed. Built and tested on my own
contacts today. ToS caveat: WhatsApp automation is against their terms; this is personal
use with a manual gate. Would love feedback.

---

## r/opensource or r/coolgithubprojects

**Title:** simple-automations: draft, review, and send personalized WhatsApp messages (Python, Playwright, openpyxl, MIT)

**Body:**

Open-source CLI that drafts a message per WhatsApp contact into an Excel file, waits for
you to review and approve, then sends only the approved rows through web.whatsapp.com.
Python + Playwright + openpyxl, cross-platform, pluggable message generation (templates or
any AI CLI). Selectors are isolated in one file since WhatsApp Web changes its HTML often,
and PRs there are especially welcome. ToS caveat: personal use with review, not bulk.

---

## r/Python

**Title:** Built a WhatsApp wish-drafter in Python (Playwright + openpyxl): drafts into a spreadsheet, you approve, then it sends

**Body:**

Sharing a small weekend project. Playwright drives web.whatsapp.com in a persistent
profile, a scraper scrolls the chat list and collects names plus the last-message preview,
openpyxl writes a review spreadsheet with a yes/no dropdown, and after you approve it sends
the chosen rows with a randomized delay and an atomic recipient check (it re-confirms the
open chat matches before pressing send, so a bad search can never message the wrong
person). Message generation is pluggable: offline templates or any AI CLI over stdin/stdout.
MIT. ToS caveat: personal use with a manual review gate, not bulk messaging. Happy to go
into the selector-fragility handling if useful.
