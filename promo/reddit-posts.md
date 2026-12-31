# Reddit posts for simple-automations

Post manually. Read each subreddit's rules first: many need a flair, allow self-promo only
on certain days, or want the link in a comment instead of the body.

Put this as the first comment (keeps links out of the body):

> Repo (MIT): https://github.com/arpitjain099/simple-automations
> 30s demo: https://youtu.be/WlyhNQkA1C8

---

## r/automation

**Title:** I made an open-source tool that drafts WhatsApp New Year wishes into a spreadsheet so I can check each one before it sends

It's New Year's Eve and I wanted to message a few hundred contacts without sending everyone the same copy-paste line. So I built a small tool.

It scrolls my WhatsApp chat list and writes a short, personal message for each contact into an Excel file. I open the file, fix whatever I want, and set "send" to no for anyone I want to skip. Then it sends the ones I kept, one at a time, with a small random gap.

Review first, send second. Nothing goes out until I have read the sheet.

It runs on your own machine through WhatsApp web, so the same thing works on Mac, Windows and Linux. The wording comes from simple templates, or from any AI you point it at.

One honest note: automating WhatsApp is against their terms. I built this for personal use on your own contacts, with a manual check before anything sends, not for bulk messaging.

Open source, MIT. Happy to hear what you would change.

---

## r/selfhosted

**Title:** A local tool to draft and send personal WhatsApp messages, with a review step. No server, no API keys.

Everything runs on your own machine. No backend, no third party, no WhatsApp Business API. It opens WhatsApp web in a local browser profile, so your session stays on your computer.

It drafts a message for each contact into an Excel file. You read it, edit it, and pick who to send to. Only then does it send.

The wording can come from a local model through Ollama, or from nothing but templates. Open source, MIT.

Honest note: automating WhatsApp is against their terms, so this is for personal use with a human checking first, not bulk messaging.

---

## r/SideProject

**Title:** I shipped a small open-source tool on New Year's Eve: draft WhatsApp wishes, check them in Excel, send only the ones you keep

Spent a couple of hours tonight on this. It reads my WhatsApp chat list, writes a message for each person into an Excel file, and I tick who to send to. Then it sends them one at a time.

Review first, send second. It runs on your own machine through WhatsApp web, and works with any AI or none. MIT.

Honest note: automating WhatsApp is against their terms, so it is for personal use with a manual check, not blasting. Would love feedback.

---

## r/LocalLLaMA

**Title:** Weekend project: a WhatsApp message drafter where the wording can run on a local model, with a manual review step

Small open-source tool that drafts a message for each WhatsApp contact into a spreadsheet, so you can read them before anything sends.

The wording step is yours to pick: templates by default, or pass something like `--ai "ollama run llama3"` and it sends each contact through that. Any command that reads stdin and writes stdout works, so a local model is fine. The tool keeps no keys of its own.

It runs on your machine through WhatsApp web. Honest note: automating WhatsApp is against their terms, so this is personal use with review, not blasting.
