"""One question from start to end, cheapest layer first: code, a ready answer, a kept answer, then the model."""

import re
from collections import namedtuple

from . import answers, kinds, prompt, signs, text

Reply = namedtuple("Reply", "text source kind person usage")
MODEL, EFFORT = "claude-haiku-5-5", "low"

_END = r"[\s!.؟?،,~🌹🌷🙏❤]*$"
_HELLO = re.compile(
    r"^(?:(?:سلام|درود|وقت بخیر|وقتتون بخیر|روز بخیر|روزتون بخیر|شب بخیر|عصر بخیر|صبح بخیر|خسته نباشید|خسته نباشی|"
    r"خوبید|خوبی|چطورید|عرض ادب|hi|hello|hey|salam)[\s!.؟?،,]*)+" + _END
)
_THANKS = re.compile(
    r"^(?:(?:خیلی|بسیار|واقعا)?\s*(?:ممنونم|ممنون|مرسی|متشکرم|تشکر|سپاسگزارم|سپاس|دمت گرم|دمتون گرم|دستتون درد نکنه|"
    r"thanks|thank you)[\s!.،,]*)+" + _END
)
_WHO = re.compile(
    r"^(?:سلام[\s،,.!]*)?(?:(?:تو|شما)\s*)?(?:کی هستی|کی هستید|چی هستی|خودت رو معرفی کن|خودتون رو معرفی کنید|اسمت چیه|"
    r"اسمتون چیه|رباتی|ربات هستی|ربات هستید|انسانی|هوش مصنوعی هستی|هوش مصنوعی هستید)" + _END
)
_PERSON = re.compile(r"\[+\s*HUMAN\s*\]+", re.I)
_OFF = re.compile(r"\[+\s*OFF\s*\]+", re.I)
_ME = re.compile(r"\[+\s*ME\s*\]+", re.I)
_LINK = re.compile(r"\b[a-z][a-z0-9+.-]{1,15}://\S+", re.I)

HELPS = "دربارهٔ محصولات، قیمت، خرید، پرداخت و سفارش‌تان بپرسید."
OFF_TOPIC = f"من فقط دربارهٔ همین فروشگاه راهنمایی می‌کنم. {HELPS}"
TO_PERSON = "این را همکارم بررسی می‌کند و همین‌جا جواب می‌دهد."


def small_talk(shop, question, talking=False):
    """The whole answer to a greeting, a thanks or «تو کی هستی؟»; "" when the message holds one word more."""
    said = text.plain(question)
    hello = f"سلام، من {shop.me()} هستم.\n{HELPS}"
    if _WHO.search(said):
        return hello
    if _HELLO.search(said):
        return "سلام، در خدمتم. بفرمایید." if talking else hello
    return "خواهش می‌کنم 🌷 هر وقت سوالی بود، همین‌جا بنویسید." if _THANKS.search(said) else ""


def ready(shop, question):
    """An answer the shop wrote, for a message that is one of its questions and nothing more."""
    said = text.normal(question)
    for ways, answer in shop.ready():
        if said in {text.normal(w) for w in ways}:
            return answer
    return ""


def finish(shop, said, prices):
    """(what the customer reads, whether a person is needed)."""
    person = bool(_PERSON.search(said))
    said = _PERSON.sub("", said).replace(prompt.OPEN, "").replace(prompt.CLOSE, "").strip()
    if _OFF.search(said):
        said = _OFF.sub("", said).strip() or OFF_TOPIC
    said = _ME.sub(lambda _: shop.me(), signs.fill(said, prices))
    return said or TO_PERSON, person


def answer(shop, question, ask, store, ledger, *, history=(), customer="", model=MODEL, effort=EFFORT, learned=(),
           pictures=(), spoken=False):  # fmt: skip
    """``ask(messages, lifetimes)`` calls the model and returns (text, whole, usage). ``pictures`` and ``spoken`` come from
    ``media.question``; an answer about a picture is never kept, because the key does not hold what is in it."""
    question = _LINK.sub("[لینک]", question or "").strip()
    for source, said in (("code", small_talk(shop, question, bool(history))), ("ready", ready(shop, question))):
        if said:
            ledger.add(shop.id, model, source)
            return Reply(said, source, kinds.kind(question), False, {})
    kind = kinds.PERSONAL if history or pictures else kinds.kind(question)
    keep = not (history or pictures) and (kind != kinds.PERSONAL or not customer)  # never an answer that holds a person's facts
    scope = "all" if prompt.everybodys(shop, kind) else "shop"
    live = keep and not kinds.weighs_prices(question)

    def call(live):
        messages = prompt.build(shop, question, history, customer, kind, live, learned, pictures, spoken)
        cache_key = answers.key(shop.id, scope, model, messages, question, effort=effort)
        if keep and (said := store.find(cache_key)) is not None:
            ledger.add(shop.id, model, "kept")
            return said, "kept", {}
        said, whole, usage = ask(messages, ledger.lifetimes(shop.id, model, messages))
        ledger.add(shop.id, model, "model", usage)
        if not whole:
            return f"{TO_PERSON}\n[[HUMAN]]", "model", usage
        if live and signs.made_up(said, messages):
            return None
        if keep:
            store.keep(cache_key, scope, said)
        return said, "model", usage

    said, source, usage = (call(True) if live else None) or call(False)
    said, person = finish(shop, said, shop.prices())
    return Reply(said, source, kind, person, usage)
