"""Command line: login, prepare, send."""

from __future__ import annotations

import argparse
import datetime as _dt
import random
import sys
import time

from wa_newyear import __version__, excel, generate, scrape
from wa_newyear.browser import Session


def _next_year() -> int:
    return _dt.date.today().year + 1


def _err(msg: str):
    print(f"error: {msg}", file=sys.stderr)


def _session(args, headless: bool):
    browser = getattr(args, "browser", "auto")
    channel = None if browser == "bundled" else browser
    return Session(headless=headless, channel=channel, cdp_url=getattr(args, "cdp", None))


def cmd_login(args) -> int:
    print("Opening WhatsApp Web. Scan the QR code with your phone if asked...")
    with _session(args, headless=False) as s:
        s.open_whatsapp()
        if s.is_logged_in(timeout_ms=4000):
            print("Already logged in. Session saved; you can run 'prepare' now.")
            return 0
        try:
            s.wait_until_logged_in(timeout_ms=180_000)
        except LookupError:
            _err("timed out waiting for login. Re-run 'login' and scan the QR.")
            return 1
        print("Logged in. Session saved; you can run 'prepare' now.")
        s.page.wait_for_timeout(1500)
    return 0


def cmd_prepare(args) -> int:
    year = args.greeting_year or _next_year()
    with _session(args, headless=args.headless) as s:
        s.open_whatsapp()
        if not s.is_logged_in(timeout_ms=15_000):
            _err("not logged in. Run 'python -m wa_newyear login' first.")
            return 1

        print("Reading your chat list...")
        contacts = scrape.collect_chats(
            s.page,
            limit=args.limit,
            skip_groups=args.skip_groups,
            on_progress=lambda n: print(f"  found {n} chats", end="\r", flush=True),
        )
        print(f"\nFound {len(contacts)} chats. Drafting messages...")

        if args.ai:
            print(f"Using AI command: {args.ai!r} (falls back to templates on failure)")
        for i, c in enumerate(contacts, 1):
            c["message"] = generate.generate(
                c["name"], c.get("preview", ""), year, ai_cmd=args.ai, seed=c["name"]
            )
            if args.ai:
                print(f"  drafted {i}/{len(contacts)}", end="\r", flush=True)
        print()

        n = excel.write(args.out, contacts)
    print(f"Wrote {n} rows to {args.out}")
    print("Next: open it, edit the 'message' column, set 'send' to yes for the ones you want,")
    print(f"      then run: python -m wa_newyear send --in {args.out}")
    return 0


def cmd_send(args) -> int:
    try:
        rows = excel.read(args.in_path)
    except FileNotFoundError:
        _err(f"{args.in_path} not found. Run 'prepare' first.")
        return 1

    approved = [r for r in rows if r.get("send", "").strip().lower() in ("yes", "y", "true", "1")]
    if not approved:
        print("No rows marked send=yes. Nothing to do.")
        print("Open the spreadsheet, set 'send' to yes on the rows you want, and run this again.")
        return 0

    mode = "DRY RUN (nothing will actually send)" if args.dry_run else "SENDING"
    print(f"{mode}: {len(approved)} message(s).")

    sent = failed = 0
    with _session(args, headless=args.headless) as s:
        s.open_whatsapp()
        if not s.is_logged_in(timeout_ms=15_000):
            _err("not logged in. Run 'python -m wa_newyear login' first.")
            return 1

        from wa_newyear import send as sender

        for idx, r in enumerate(approved, 1):
            name = r["name"]
            msg = r.get("message", "")
            try:
                opened = sender.send_message(s.page, name, msg, dry_run=args.dry_run)
                status = "dry-run" if args.dry_run else "sent"
                excel.update_status(args.in_path, r["_row"], status)
                sent += 1
                print(f"  [{idx}/{len(approved)}] {status}: {opened}")
            except Exception as exc:  # noqa: BLE001 - record and continue
                failed += 1
                excel.update_status(args.in_path, r["_row"], "failed", str(exc))
                print(f"  [{idx}/{len(approved)}] FAILED: {name}: {exc}")

            if idx < len(approved):
                delay = random.uniform(args.min_delay, args.max_delay)
                time.sleep(delay)

    print(f"Done. {sent} ok, {failed} failed. Statuses written back to {args.in_path}.")
    return 0 if failed == 0 else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="wa_newyear",
        description="Draft, review, and send personalized New Year wishes on WhatsApp Web.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    def add_browser_opts(sp):
        sp.add_argument("--browser", default="auto",
                        help='browser to drive: auto (detect Chrome/Edge), chrome, msedge, or bundled')
        sp.add_argument("--cdp", default=None, metavar="URL",
                        help="attach to a running Chrome (e.g. http://localhost:9222) and reuse its session")

    pl = sub.add_parser("login", help="open the browser and sign in (one time)")
    add_browser_opts(pl)
    pl.set_defaults(func=cmd_login)

    pp = sub.add_parser("prepare", help="draft wishes into a spreadsheet")
    pp.add_argument("--out", default="wishes.xlsx", help="output file (default wishes.xlsx)")
    pp.add_argument("--limit", type=int, default=None, help="stop after N contacts")
    pp.add_argument("--skip-groups", action="store_true", help="ignore group chats")
    pp.add_argument("--ai", default=None, help='draft each message with an AI CLI, e.g. "claude -p"')
    pp.add_argument("--greeting-year", type=int, default=None, help="year to wish (default: next year)")
    pp.add_argument("--headless", action="store_true", help="hide the browser window")
    add_browser_opts(pp)
    pp.set_defaults(func=cmd_prepare)

    ps = sub.add_parser("send", help="send the rows you approved")
    ps.add_argument("--in", dest="in_path", default="wishes.xlsx", help="spreadsheet to read")
    ps.add_argument("--min-delay", type=float, default=4.0, help="min seconds between messages")
    ps.add_argument("--max-delay", type=float, default=9.0, help="max seconds between messages")
    ps.add_argument("--dry-run", action="store_true", help="do everything except press enter")
    ps.add_argument("--headless", action="store_true", help="hide the browser window")
    add_browser_opts(ps)
    ps.set_defaults(func=cmd_send)

    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
