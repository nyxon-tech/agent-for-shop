"""One spelling for a question, however it was typed."""

import re
import unicodedata

_LETTERS = str.maketrans(
    {"ي": "ی", "ى": "ی", "ئ": "ی", "ك": "ک", "ة": "ه", "ۀ": "ه", "أ": "ا", "إ": "ا", "ٱ": "ا", "آ": "ا", "ؤ": "و",
     "ء": None, "ـ": None, "٪": "%", "٫": ".", "٬": None, "\u200c": " ", "\u200f": None, "\u200e": None,
     "\ufe0f": None}
)  # fmt: skip
_HARAKAT = re.compile("[\u064b-\u065f\u0670]")
# Only these are loosened. Any other sign stays, because the model reads it too: a sentence written in invisible
# Unicode tags or in Braille must not share a key with the question it hides behind.
_LOOSE = re.compile(r"[\s!?؟،,؛;:()\[\]\"'«»“”‘’…–—_~🙏🌹🌺🌸❤😊🙂😍😘👋👍]+")
_STRETCHED = re.compile(r"([^\W\d])\1{2,}")
# Politeness only: a word that could change what is asked never belongs here.
_POLITE = re.compile(
    r"\b(?:سلام|درود|وقت(?:تون|تان)? بخیر|روز(?:تون|تان)? بخیر|شب(?:تون|تان)? بخیر|عصر(?:تون|تان)? بخیر|صبح بخیر|"
    r"خسته نباشید|خسته نباشی|ببخشید|لطفا|لطفن|ممنون(?:م)?|مرسی|سپاس|تشکر|با تشکر|hi|hello|please|thanks|thank you)\b"
)
_COMMON = frozenset(
    "سلام درود لطفا ممنون مرسی این اون ان است هست هستش دارید دارین داری برای واسه چطور چطوری چجور چجوری چگونه "
    "کنم کنیم کنید باید میشه چیه چیست چنده چقدر کجا کجاست کدوم کدام های ها توی روی اگه اگر شما".split()
)
_RULED = re.compile(r"<!--.*?-->", re.S)


def digits(text):
    return "".join(str(unicodedata.digit(c)) if c.isdigit() and unicodedata.digit(c, None) is not None else c for c in text)


def plain(text):
    """For matching words: one alphabet, Latin digits, single spaces."""
    return " ".join(digits(_HARAKAT.sub("", str(text or "")).lower().translate(_LETTERS)).split())


def normal(question):
    """For a cache key: the words and their order stay, only how they were typed is loosened."""
    text = digits(_HARAKAT.sub("", unicodedata.normalize("NFKC", str(question)).lower().translate(_LETTERS)))
    text = " ".join(_LOOSE.sub(" ", _STRETCHED.sub(r"\1", text)).split())
    bare = " ".join(w.strip("./+-") for w in _POLITE.sub(" ", text).split())
    return " ".join(bare.split()) or text


def words(text):
    """The words that say what a text is about."""
    return {w for w in re.findall(r"\w{3,}", plain(text)) if w not in _COMMON}


def near(text, said):
    """Whether a text shares a word with the words of a question."""
    return any(w in other or other in w for w in said for other in words(text))


def uncommented(markdown):
    """A file without the notes written for the person who fills it in."""
    return _RULED.sub("", markdown).strip()
