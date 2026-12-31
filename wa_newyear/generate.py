"""Draft a greeting for one contact, from built-in templates or any external AI CLI."""

from __future__ import annotations

import random
import subprocess

# Varied templates so you are not sending the identical sentence to everyone, which is
# both nicer to receive and the single biggest thing that makes bulk messaging look like
# spam. {name} is the contact's first name, {year} the year being wished in.
TEMPLATES = [
    "Happy New Year, {name}! Wishing you a wonderful {year} full of good health and good times. ",
    "Hey {name}, happy new year! Hope {year} is your best one yet. Let's catch up soon.",
    "Wishing you and your family a very happy {year}, {name}! Take care and stay in touch.",
    "Happy {year}, {name}! Thank you for everything this year. Here's to an even better one ahead.",
    "{name}, happy new year! May {year} bring you health, happiness, and a few good surprises.",
    "Cheers to {year}, {name}! Wishing you success and lots of joy in the year ahead.",
    "Happy New Year {name}! Grateful to know you. Hope {year} treats you kindly.",
    "Hi {name}, sending you warm wishes for a happy and healthy {year}. Talk soon!",
]


def first_name(name: str) -> str:
    name = (name or "").strip()
    if not name:
        return "there"
    # Phone-number-only contacts (not saved) have no real name to use.
    if name.lstrip("+").replace(" ", "").replace("-", "").isdigit():
        return "there"
    # Take the first token, but only if it starts with a letter; otherwise fall back so
    # we never greet someone as "+354" or an emoji.
    token = name.split()[0]
    if token and token[0].isalpha():
        return token
    return "there"


def _template_message(name: str, year: int, rng: random.Random) -> str:
    fn = first_name(name)
    tpl = rng.choice(TEMPLATES)
    return tpl.format(name=fn, year=year).strip()


def _ai_message(ai_cmd: str, name: str, preview: str, year: int, timeout: int = 60) -> str:
    """Run an external AI CLI, piping a prompt to stdin, using its stdout as the message."""
    prompt = (
        f"Write one short, warm, personal Happy New Year message for a WhatsApp contact.\n"
        f"Contact name: {name}\n"
        f"Their last message preview (for tone/context, may be empty): {preview!r}\n"
        f"Wish them a happy {year}. Use their first name. One or two sentences, no hashtags, "
        f"no quotation marks around the whole thing. Output only the message text."
    )
    proc = subprocess.run(
        ai_cmd,
        shell=True,
        input=prompt,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    out = (proc.stdout or "").strip().strip('"').strip()
    if proc.returncode != 0 or not out:
        raise RuntimeError(
            f"AI command failed (exit {proc.returncode}): {(proc.stderr or '').strip()[:200]}"
        )
    return out


def generate(name, preview, year, ai_cmd=None, seed=None):
    """Return a greeting string. Falls back to a template if the AI command fails."""
    rng = random.Random(seed if seed is not None else name)
    if ai_cmd:
        try:
            return _ai_message(ai_cmd, name, preview, year)
        except Exception:
            # Never let one AI hiccup abort the whole run; fall back and keep going.
            return _template_message(name, year, rng)
    return _template_message(name, year, rng)
