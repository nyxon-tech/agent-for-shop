"""Prices that stay live inside a kept answer.

The catalogue the model reads holds a sign like [[P12]] where an amount would be, and the amount of this moment
is written in its place at every sending. A price change then needs no new answer.
"""

import re

from .text import digits

_SIGN = re.compile(r"\[+\s*P\s*(\d+)\s*\]+(?:\s*(?:تومان|تومن|تومون))?", re.I)
_PRICE = re.compile(r"(\d[\d,٬،.]*)\s*(هزار|میلیون)?\s*(?:تومان|تومن|تومون)")
_TIMES = {"": 1, "هزار": 1_000, "میلیون": 1_000_000}
UNKNOWN = "قیمت روز در فروشگاه"


def amount(toman):
    return f"{int(toman):,} تومان"


def sign(product_id):
    return f"[[P{int(product_id)}]]"


def fill(text, prices):
    """``prices`` is {product id: toman}, read at the moment of sending."""

    def of(match):
        value = prices.get(int(match[1]))
        return UNKNOWN if value is None else amount(value)

    return _SIGN.sub(of, text)


def amounts(text):
    """The sums a text names, in toman: «۵۰ هزار تومان» and «50,000 تومان» are one."""
    found = set()
    for number, times in _PRICE.findall(digits(text or "")):
        number = re.sub(r"[,٬،]|\.(?=\d{3}(?!\d))", "", number).rstrip(".")
        try:
            found.add(round(float(number) * _TIMES[times]))
        except ValueError:
            found.add(number)
    return found


def made_up(text, messages):
    """The amounts an answer names that nothing the model was told holds."""
    return amounts(text) - set().union(*(amounts(m["content"]) for m in messages))
