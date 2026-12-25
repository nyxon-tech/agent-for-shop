"""Draw the README's images, in English and Persian. Every letter is Vazirmatn turned into an outline, because GitHub
shows an SVG as a picture and loads no font for it; the prices come from shopkit, so they are never typed by hand.

    uv run --no-project --with fonttools --with uharfbuzz python tools/readme_art.py PATH/TO/nyxon-docs/brand
"""

import re
import sys
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "agent-for-shop"
sys.path.insert(0, str(SKILL / "scripts"))
from shopkit import cost, prompt  # noqa: E402
from shopkit.shop import Shop  # noqa: E402

BRAND, OUT = Path(sys.argv[1]), ROOT / "assets" / "readme"
VOID, STAR, ACCENT, CREAM, MUTED = "#090B14", "#A8B2FF", "#5B57E6", "#F3F0E8", "#646879"
REGULAR, MEDIUM, BOLD, EXTRA = "Regular", "Medium", "Bold", "ExtraBold"
MODEL = "claude-haiku-5-5"


class Face:
    def __init__(self, weight):
        path = BRAND / "fonts" / f"Vazirmatn-{weight}.ttf"
        self.weight, self.tt = weight, TTFont(path)
        self.hb, self.glyphs, self.order = hb.Font(hb.Face(path.read_bytes())), self.tt.getGlyphSet(), self.tt.getGlyphOrder()
        self.em = self.tt["head"].unitsPerEm


FACES = {}


def face(weight):
    return FACES.setdefault(weight, Face(weight))


def runs(text, rtl):
    """[(part, is right to left)] in the order they are drawn from left to right."""

    def side(ch):
        if re.match(r"[A-Za-z0-9۰-۹]", ch):
            return False
        return True if re.match(r"[\u0600-\u06ff\u200c]", ch) else None

    sides = [side(c) for c in text]
    for i, s in enumerate(sides):
        if s is None:
            before = next((x for x in reversed(sides[:i]) if x is not None), rtl)
            after = next((x for x in sides[i + 1 :] if x is not None), rtl)
            sides[i] = before if before == after else (False if text[i] in "$" and not after else rtl)
    parts = []
    for ch, s in zip(text, sides):
        if parts and parts[-1][1] == s:
            parts[-1][0] += ch
        else:
            parts.append([ch, s])
    return parts[::-1] if rtl else parts


class Canvas:
    def __init__(self, width, height, title, desc, rtl=False):
        self.w, self.h, self.title, self.desc, self.rtl = width, height, title, desc, rtl
        self.defs, self.body = {}, []

    def add(self, raw):
        self.body.append(raw)

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:.4g}" height="{h:g}" rx="{r}" fill="{fill}" {extra}/>')

    def text(self, x, y, said, size, fill=CREAM, weight=MEDIUM, anchor="start", rtl=None):
        """``anchor`` start is the side a reader begins from: the right in Persian."""
        rtl = self.rtl if rtl is None else rtl
        f, placed, pen = face(weight), [], 0
        for part, right in runs(said, rtl):
            buf = hb.Buffer()
            buf.add_str(part)
            buf.guess_segment_properties()
            buf.direction = "rtl" if right else "ltr"
            hb.shape(f.hb, buf)
            for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
                placed.append((f.order[info.codepoint], pen + pos.x_offset, pos.y_offset))
                pen += pos.x_advance
        scale = size / f.em
        width = pen * scale
        left = {"start": x - width if rtl else x, "end": x if rtl else x - width, "middle": x - width / 2}[anchor]
        out = []
        for name, gx, gy in placed:
            ref = f"{f.weight[0]}{f.tt.getGlyphID(name)}"
            if ref not in self.defs:
                pen_ = SVGPathPen(f.glyphs, ntos=lambda n: f"{n:g}")
                f.glyphs[name].draw(pen_)
                self.defs[ref] = pen_.getCommands()
            if self.defs[ref]:
                out.append(f'<use href="#{ref}" x="{gx:g}" y="{-gy:g}" transform="scale(1 -1)"/>' if not gy else
                           f'<use href="#{ref}" x="{gx:g}" y="{gy:g}" transform="scale(1 -1)"/>')  # fmt: skip
        self.add(f'<g fill="{fill}" transform="translate({left:.2f} {y:g}) scale({scale:.5f})">{"".join(out)}</g>')
        return width

    def save(self, name):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items() if d)
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc>'
            f"<defs>{defs}</defs>{''.join(self.body)}</svg>\n",
            encoding="utf-8",
        )


def money(amount):
    return f"${amount:.5f}"


# What one question costs when the rules and the shop are read from the cache; the token counts are the live system's.
ONE = cost.dollars(MODEL, cached=2950, input=350, output=250)

HERO = {
    False: {
        "lines": ("agent", "for shop"),
        "says": ("Teach an AI agent one shop.", "Keep its answers true and its bill small."),
        "shop": "Ladan Coffee",
        "head": ("asked", "answered by", "paid"),
        "rows": (("Hi there", "code"), ("What are your hours?", "ready"), ("How can I pay?", "kept"),
                 ("Delivery to Shiraz?", "model")),
        "free": "free", "total": "Total",
    },
    True: {
        "lines": ("ایجنت", "فروشگاه"),
        "says": ("فروشگاه را یادش بدهید؛", "جوابش درست باشد و خرجش کم."),
        "shop": "قهوهٔ لادن",
        "head": ("پرسید", "جواب از", "هزینه"),
        "rows": (("سلام، خسته نباشید", "کد"), ("ساعت کارتون چیه؟", "آماده"), ("روش پرداخت چیه؟", "نگه‌داشته"),
                 ("به شیراز کی می‌رسه؟", "مدل")),
        "free": "رایگان", "total": "جمع",
    },
}  # fmt: skip


def hero(rtl):
    t = HERO[rtl]
    c = Canvas(1200, 520, "agent-for-shop", f"{' '.join(t['lines'])}. {' '.join(t['says'])}", rtl)
    c.rect(0, 0, 1200, 520, ACCENT, 20)
    x = 1136 if rtl else 64
    size = 124 if rtl else 128
    c.text(x, 176, t["lines"][0], size, CREAM, EXTRA)
    c.text(x, 176 + (138 if rtl else 122), t["lines"][1], size, CREAM, EXTRA)
    for i, line in enumerate(t["says"]):
        c.text(x, 400 + i * 40, line, 27, CREAM, MEDIUM)

    left, width, bottom, tooth = (64 if rtl else 632), 504, 452, 14
    n = width // (tooth * 2)
    step = width / n / 2
    teeth = "".join(f"L{left + width - step * (2 * i + 1):.1f} {bottom + tooth}L{left + width - step * (2 * i + 2):.1f} {bottom}"
                    for i in range(n))  # fmt: skip
    c.add(f'<path d="M{left} 0H{left + width}V{bottom}{teeth}Z" fill="{CREAM}"/>')
    near, far = (left + width - 34, left + 34) if rtl else (left + 34, left + width - 34)
    middle = left + (170 if rtl else width - 178)
    line = f'stroke="{VOID}" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"'
    c.text(left + width / 2, 62, t["shop"], 30, VOID, BOLD, "middle")
    y = 112
    for at, head, anchor in ((near, t["head"][0], "start"), (middle, t["head"][1], "middle"), (far, t["head"][2], "end")):
        c.text(at, y, head, 17, MUTED, MEDIUM, anchor)
    c.add(f'<path d="M{left + 34} {y + 20}H{left + width - 34}" {line}/>')
    for i, (asked, by) in enumerate(t["rows"]):
        y = 172 + i * 52
        paid = i == len(t["rows"]) - 1
        c.text(near, y, asked, 21, VOID, MEDIUM)
        c.text(middle, y, by, 19, ACCENT, BOLD, "middle")
        c.text(far, y, money(ONE) if paid else t["free"], 21, VOID, BOLD if paid else MEDIUM, "end")
    c.add(f'<path d="M{left + 34} 358H{left + width - 34}" {line}/>')
    c.text(near, 412, t["total"], 30, VOID, EXTRA)
    c.text(far, 412, money(ONE), 34, VOID, EXTRA, "end")
    c.save(f"hero{'-fa' if rtl else ''}.svg")


ORDER = {
    False: {
        "title": "The same beginning is read back, not paid for again",
        "parts": ("rules", "this shop", "notes", "question"),
        "rows": ("First question", "Next question", "A clock at the top"),
        "notes": ("written once", "read back", "nothing matches, all of it is paid again"),
        "per": "1,000 such questions",
    },
    True: {
        "title": "شروع یکسان دوباره خوانده می‌شود، دوباره پولش داده نمی‌شود",
        "parts": ("قوانین", "همین فروشگاه", "یادداشت", "سوال"),
        "rows": ("سوال اول", "سوال بعدی", "ساعت در بالای متن"),
        "notes": ("یک بار نوشته می‌شود", "از کش خوانده می‌شود", "چیزی یکی نیست، همه‌اش دوباره پول می‌خواهد"),
        "per": "۱۰۰۰ سوالِ این‌طوری",
    },
}


def order(rtl):
    """Three calls drawn to scale from the example shop's own prompt."""
    t = ORDER[rtl]
    shop = Shop(SKILL / "assets" / "example-shop")
    sizes = [round(len(m["content"]) / 2.3) for m in prompt.build(shop, "روش پرداخت چیه؟", live=True)]
    kept, rest = sum(sizes[:3]), sum(sizes[3:])
    sizes = [*sizes[:3], rest]
    clock = 12
    paid = [cost.dollars(MODEL, write=kept, input=rest), cost.dollars(MODEL, cached=kept, input=rest),
            cost.dollars(MODEL, write=kept + clock, input=rest)]  # fmt: skip
    c = Canvas(1200, 560, t["title"], " ".join(f"{r}: ${p * 1000:.2f}." for r, p in zip(t["rows"], paid)), rtl)
    c.rect(1, 1, 1198, 558, VOID, 20, f'stroke="{STAR}" stroke-opacity="0.28" stroke-width="2"')
    x = 1144 if rtl else 56
    c.text(x, 78, t["title"], 32, CREAM, BOLD)
    full, wide = 860, sum(sizes)
    for row, (name, note, dollars) in enumerate(zip(t["rows"], t["notes"], paid)):
        top = 156 + row * 128
        c.text(x, top - 14, name, 21, CREAM, BOLD)
        c.text((x - full) if rtl else x + full, top - 14, note, 18, STAR, REGULAR, "end")
        at = 0.0
        for i, size in enumerate(sizes):
            w = size / wide * full
            if row == 2 and i == 0:  # the clock pushes everything along
                c.rect(x - 14 if rtl else x, top, 11, 52, STAR, 3)
                at, w = 14, w - 14
            left = x - at - w if rtl else x + at
            solid = row != 1 or i == 3
            look = "" if solid else f'fill-opacity="0.16" stroke="{STAR}" stroke-opacity="0.7" stroke-width="1.5"'
            c.rect(left, top, w - 3, 52, (CREAM if i == 3 else ACCENT) if solid else STAR, 6, look)
            if w > 90:
                c.text(left + (w - 3) / 2, top + 34, t["parts"][i], 20, CREAM, MEDIUM, "middle")
            at += w
        c.text(56 if rtl else 1144, top + 38, f"${dollars * 1000:.2f}", 36, CREAM if row != 1 else STAR, EXTRA, "end")
    c.text(56 if rtl else 1144, 132, t["per"], 18, "#C9CCDA", REGULAR, "end")
    legend = 526
    names = t["parts"][2:]
    at = x
    for name, colour in zip(names, (ACCENT, CREAM)):
        c.rect(at - 16 if rtl else at, legend - 13, 16, 16, colour, 4)
        w = c.text(at - 26 if rtl else at + 26, legend, name, 17, "#C9CCDA", REGULAR)
        at += (-1 if rtl else 1) * (w + 62)
    c.save(f"prompt-order{'-fa' if rtl else ''}.svg")
    return paid


HEADS = {
    "why": ("Why it costs so little", "چرا این‌قدر کم‌خرج است"),
    "install": ("Install", "نصب"),
    "first-shop": ("Your first shop", "اولین فروشگاه"),
    "files": ("What the agent knows", "ایجنت چه چیزهایی می‌داند"),
    "inside": ("What is inside", "داخل مخزن چیست"),
    "checked": ("What was tested", "چه چیزی آزمایش شده"),
}


def head(name, rtl):
    """A shelf tag: the hole is on the side the reader starts from."""
    said = HEADS[name][rtl]
    c = Canvas(1200, 92, said, said, rtl)
    c.rect(1, 1, 1198, 90, VOID, 16, f'stroke="{STAR}" stroke-opacity="0.28" stroke-width="2"')
    c.rect(1112 if rtl else 0, 0, 88, 92, ACCENT, 16)
    c.rect(1112 if rtl else 64, 0, 24, 92, ACCENT)
    c.add(f'<circle cx="{1156 if rtl else 44}" cy="46" r="13" fill="{CREAM}"/>')
    c.text(1084 if rtl else 116, 60, said, 38, CREAM, BOLD)
    c.save(f"head-{name}{'-fa' if rtl else ''}.svg")


def powered(rtl):
    said = "قدرت‌گرفته از" if rtl else "Powered by"
    logo = (BRAND / "logo" / "nyxon-logo-dark-mode.svg").read_text(encoding="utf-8")
    drawn = re.sub(r' (?:class|id|data-char)="[^"]*"', "", logo[logo.index("<g ") : logo.rindex("</svg>")])
    c = Canvas(360, 72, f"{said} {'نیکسون' if rtl else 'NYXON'}", "NYXON, nyxon.tech", rtl)
    c.rect(1, 1, 358, 70, VOID, 35, f'stroke="{STAR}" stroke-opacity="0.35" stroke-width="2"')
    width = 158
    c.text(328 if rtl else 32, 43, said, 20, "#C9CCDA", MEDIUM)
    c.add(f'<g transform="translate({32 if rtl else 328 - width} 24) scale({width / 1139:.5f})">{drawn}</g>')
    c.save(f"powered-by-nyxon{'-fa' if rtl else ''}.svg")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for right in (False, True):
        hero(right)
        paid = order(right)
        powered(right)
        for one in HEADS:
            head(one, right)
    print("one question", money(ONE), "| input of 1,000:", [round(p * 1000, 3) for p in paid])
