"""The person's own replies become notes the agent follows."""

import re
from pathlib import Path

from . import text
from .redact import redact
from .shop import NOTE_HEADINGS, NOTES_MOST

PROMPT = Path(__file__).resolve().parents[2] / "assets" / "prompts" / "learn.fa.md"
MOST_PAIRS, MOST_CHARS, BATCH = 300, 600, 30


def pair(question, answer, names=()):
    """One question and the person's reply, fit to be stored; None when nothing of use is left."""
    asked, said = (redact(t, names)[:MOST_CHARS] for t in (question, answer))
    return {"question": asked, "answer": said} if text.words(asked) and text.words(said) else None


def messages(notes, pairs):
    talks = "\n\n".join(f"مشتری: {p['question']}\nپشتیبان: {p['answer']}" for p in pairs[:MOST_PAIRS])
    return [
        {"role": "system", "content": text.uncommented(PROMPT.read_text(encoding="utf-8"))},
        {"role": "user", "content": f"یادداشت‌های فعلی:\n{notes or '(خالی)'}\n\nگفتگوهای تازه:\n{talks}"},
    ]


def valid_notes(answer):
    """The model's notes when they have exactly the three headings, redacted once more; "" keeps the old ones."""
    body = re.sub(r"^```\w*\n|\n```$", "", (answer or "").strip())
    headings = tuple(line.strip() for line in body.splitlines() if line.startswith("#"))
    if headings != NOTE_HEADINGS or not body.startswith("#") or len(body) > NOTES_MOST:
        return ""
    return redact(body)
