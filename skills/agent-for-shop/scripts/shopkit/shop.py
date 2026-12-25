"""One shop, read from its folder of Markdown files (the templates are in assets/shop)."""

import datetime as dt
import re
from collections import namedtuple
from pathlib import Path

from . import signs, text

BLANKS = ("[…]", "[...]")
Field = namedtuple("Field", "key label most must")
FIELDS = (
    Field("name", "نام فروشگاه", 80, True),
    Field("about", "معرفی کوتاه", 500, True),
    Field("channel", "کانال اطلاع‌رسانی", 300, False),
    Field("website", "سایت فروش", 300, False),
    Field("support", "آیدی پشتیبانی", 400, True),
    Field("links", "لینک‌های دیگر", 500, False),
    Field("hours", "ساعت پاسخ‌گویی پشتیبان", 300, False),
    Field("payment", "روش‌های پرداخت", 600, True),
    Field("delivery", "تحویل و ارسال", 600, False),
    Field("steps", "مرحله‌های خرید", 600, True),
    Field("faq", "سوالات متداول", 2500, False),
    Field("rules", "قوانین خرید", 1500, False),
    Field("refund", "بازگشت پول و تعویض", 500, False),
    Field("recommend", "چه چیزی را پیشنهاد بدهد", 600, False),
    Field("tone", "لحن پاسخ‌ها", 300, False),
    Field("never", "چیزهایی که نباید بگوید", 600, False),
)
MANNER = ("tone", "never")  # how it answers; every answer hangs on them, the rest is what it knows
NOTE_HEADINGS = ("## لحن و عبارت‌ها", "## پاسخ‌های آماده", "## مواردی که باید به پشتیبان سپرده شود")
TRAINING_MOST, NOTES_MOST, NOTICE_MOST, MOST_NOTICES = 6000, 6000, 500, 20
MOST_PRODUCTS, MOST_ARTICLES, ARTICLES_CHARS = 40, 3, 3500
TEHRAN = dt.timezone(dt.timedelta(hours=3, minutes=30))
Product = namedtuple("Product", "id name price about available")
Notice = namedtuple("Notice", "subject until body")


def finished(value):
    """A text without the lines that still hold an empty place of the template."""
    return "\n".join(line for line in value.splitlines() if not any(b in line for b in BLANKS)).strip()


def sections(markdown, level=2):
    """{heading: body} of one level, in order."""
    out, current = {}, None
    for line in text.uncommented(markdown).splitlines():
        if line.startswith("#" * level + " "):
            current = line[level + 1 :].strip()
            out[current] = []
        elif current is not None:
            out[current].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def rows(markdown):
    """The cells of a Markdown table's rows, without its head."""
    lines = [line.strip() for line in text.uncommented(markdown).splitlines() if line.strip().startswith("|")]
    return [[c.strip() for c in line.strip("|").split("|")] for line in lines[2:]]


class Shop:
    def __init__(self, folder, today=None):
        self.folder = Path(folder)
        self.today = today or dt.datetime.now(TEHRAN).date()
        self.raw_fields = {}
        found = sections(self.read("SHOP.md"))
        for field in FIELDS:
            self.raw_fields[field.key] = found.get(field.label, "")

    def read(self, name):
        path = self.folder / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    @property
    def id(self):
        return self.folder.resolve().name

    def field(self, key):
        return finished(self.raw_fields[key])

    def told(self, keys):
        return "\n".join(f"{f.label}: {self.field(f.key)}" for f in FIELDS if f.key in keys and self.field(f.key))

    def facts(self):
        return self.told([f.key for f in FIELDS if f.key not in MANNER])

    def manner(self):
        return self.told(MANNER)

    def me(self):
        """How the assistant introduces itself: its own name when the shop chose one, then whose it is."""
        chosen = finished(sections(self.read("SHOP.md")).get("نام دستیار", ""))
        return "، ".join(filter(None, (chosen, f"دستیار هوشمند {self.field('name') or 'فروشگاه'}")))

    def products(self):
        out = []
        for cells in rows(self.read("PRODUCTS.md")):
            if len(cells) < 5 or any(b in "".join(cells) for b in BLANKS):
                continue
            price = re.sub(r"[^\d]", "", text.digits(cells[2]))
            out.append(Product(int(text.digits(cells[0])), cells[1], int(price or 0), cells[3], cells[4] in ("بله", "yes")))
        return out

    def prices(self):
        return {p.id: p.price for p in self.products() if p.available and p.price}

    def catalogue(self, live=False):
        """``live``: a sign in the place of each price. What is sold out is named, never priced."""
        lines, listed = [], self.products()
        for p in [p for p in listed if p.available][:MOST_PRODUCTS]:
            price = (signs.sign(p.id) if live else signs.amount(p.price)) if p.price else "قیمت با پشتیبان"
            lines.append("- " + " | ".join(filter(None, (p.name, price, p.about))))
        lines += [f"- {p.name} | فعلاً ناموجود" for p in listed if not p.available][:MOST_PRODUCTS]
        return "\n".join(lines)

    def training(self):
        return finished(text.uncommented(self.read("TRAINING.md")).partition("\n")[2])[:TRAINING_MOST]

    def notes(self):
        body = finished(text.uncommented(self.read("NOTES.md")))[:NOTES_MOST]
        return body if any(line and not line.startswith("#") for line in body.splitlines()) else ""

    def notes_by_hand(self):
        """When a person last wrote the notes, "" when they are as they were learned."""
        found = re.search(r"<!--\s*by hand:\s*(\S+)\s*-->", self.read("NOTES.md"))
        return found[1] if found else ""

    def notices(self):
        """What the shop's people want said now; one past its day is gone by itself."""
        out = []
        for subject, body in sections(self.read("NOTICES.md")).items():
            until = re.match(r"تا:\s*(\d{4}-\d{2}-\d{2}|همیشه)\s*\n", text.digits(body) + "\n")
            if not until or any(b in subject + body for b in BLANKS):
                continue
            if until[1] != "همیشه" and dt.date.fromisoformat(until[1]) < self.today:
                continue
            out.append(Notice(subject, until[1], body.partition("\n")[2].strip()[:NOTICE_MOST]))
        return out[:MOST_NOTICES]

    def ready(self):
        """[(the ways it is asked, the answer)] written by the shop."""
        out = []
        for body in sections(self.read("READY.md")).values():
            asked, _, answer = body.partition("جواب:")
            answer = finished(answer)
            ways = [w.strip() for w in asked.replace("سوال:", "").replace("\n", " ").split("|") if w.strip()]
            if ways and answer:
                out.append((ways, answer))
        return out

    def articles(self, question):
        """The few articles that share the most words with the question."""
        said, scored = text.words(question), []
        for path in sorted((self.folder / "articles").glob("*.md")):
            body = finished(text.uncommented(path.read_text(encoding="utf-8")))
            title, _, rest = body.partition("\n")
            if not rest.strip():  # still the template: only its title is finished
                continue
            score = 3 * len(said & text.words(title)) + len(said & text.words(body))
            if score:
                scored.append((-score, path.name, body))
        return "\n\n".join(body for _, _, body in sorted(scored)[:MOST_ARTICLES])[:ARTICLES_CHARS]
