"""A text without what names a person, reaches an account or opens a service."""

import re

_INVISIBLE = re.compile("[\u200b\u200e\u200f\u202a-\u202e\u2060-\u2069\ufeff]")
_RULES = (
    (re.compile(r"\b[a-z][a-z0-9+.-]{1,15}://\S+", re.I), "[لینک]"),
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[ایمیل]"),
    (re.compile(r"\b(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,24}(?::\d+)?(?:/\S*)?(?![\w@])", re.I), "[لینک]"),
    (re.compile(r"(?<!\w)@[A-Za-z0-9_]{3,}"), "[یوزرنیم]"),
    (re.compile(r"(?<!\d)\d{6,}:[A-Za-z0-9_-]{20,}"), "[توکن]"),
    (re.compile(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", re.I), "[شناسه]"),
    (re.compile(r"(?<!\d)\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?(?!\d)"), "[آدرس]"),
    (re.compile(r"(رمز(?:\s*عبور)?|پسورد|گذرواژه|یوزر(?:نیم)?|نام\s*کاربری|pass(?:word)?|user(?:name)?|token|key)"
                r"\s*[:：=]\s*\S+", re.I), r"\1: [محرمانه]"),
    # «رمز شما Ab12x»: no colon, but the word is near and the value holds a digit
    (re.compile(r"((?:رمز|پسورد|گذرواژه|یوزر|نام\s*کاربری|pass|user)[^\n\d]{0,20}?\s)(?=[!-~]*\d)[!-~\d]{4,}", re.I),
     r"\1[محرمانه]"),
    (re.compile(r"\bIR[\s-]?\d[\d\s-]{15,}\d", re.I), "[شماره]"),
    (re.compile(r"[+＋]?\(?\d(?:[\s\u200c().\-_*/]{0,2}\d){7,}"), "[شماره]"),
    (re.compile(r"\d{7,}"), "[شماره]"),
    (re.compile(r"(?=[A-Za-z0-9_+/=-]*\d)[A-Za-z0-9_+/=-]{16,}"), "[شناسه]"),
    (re.compile(r"[A-Za-z0-9_+/=-]{28,}"), "[شناسه]"),
)  # fmt: skip
_SECRETS = re.compile(
    r"sk-[A-Za-z0-9_-]{16,}|(?<!\d)\d{6,}:[A-Za-z0-9_-]{30,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|"
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
_CARD = re.compile(r"(?<!\d)\d{4}(?:[ -]?\d{4}){3}(?!\d)")


def redact(text, names=()):
    text = _INVISIBLE.sub("", text or "")
    for rule, mark in _RULES:
        text = rule.sub(mark, text)
    parts = {p for n in names for p in [str(n or "").strip().lstrip("@"), *str(n or "").split()] if len(p) >= 2}
    for name in sorted(parts, key=len, reverse=True):
        text = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", "[نام]", text, flags=re.I)
    return re.sub(r"[ \t]{2,}", " ", text).strip()


def secrets(text):
    """How many provider keys, bot tokens and private keys a text holds; the values are never returned."""
    return len(_SECRETS.findall(text or ""))


def cards(text):
    from .text import digits

    return len(_CARD.findall(digits(text or "")))
