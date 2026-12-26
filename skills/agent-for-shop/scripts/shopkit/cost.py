"""What a call costs, how long a prefix is worth keeping at the provider, and a ledger of both.

Prices are US dollars per million tokens, read on 2026-12-25 for Claude and 2026-12-24 for the others. They go
stale: read the provider's price page before you quote one.
"""

import math
import sqlite3
import time
from collections import namedtuple

Price = namedtuple("Price", "input cached write output")
PRICES = {
    "claude-haiku-5-5": Price(0.10, 0.01, 0.125, 0.50),  # five times this for a prompt over 100,000 tokens
    "claude-sonnet-5-6": Price(2.00, 0.10, 2.50, 10.00),
    "claude-opus-5-6": Price(4.00, 0.20, 5.00, 20.00),
    "gpt-6-luna": Price(0.10, 0.01, 0.125, 0.50),
    "gpt-6.1-terra": Price(1.00, 0.05, 1.25, 5.00),
    "gpt-6.2-sol": Price(2.00, 0.10, 2.50, 10.00),
    "deepseek-flash": Price(0.30, 0.006, 0.0, 1.20),
    "deepseek-v4-pro": Price(1.32, 0.044, 0.0, 3.96),
}
LONG_PROMPT = {"claude-haiku-5-5": (100_000, 5)}
FIVE_MINUTES, HALF_HOUR, HOUR, HALF_DAY = 300, 1800, 3600, 43_200
HOUR_WRITE = 1.6  # an hour's write is 2x the input price, five minutes' is 1.25x
RECENT = 20

# What a provider sells: (seconds, the write's price in short writes, seconds a read adds at least).
Life = namedtuple("Life", "seconds times renews")
CLAUDE = (Life(FIVE_MINUTES, 1, FIVE_MINUTES), Life(HOUR, HOUR_WRITE, HOUR))
OPENAI = (Life(HALF_HOUR, 1, HALF_HOUR), Life(HALF_DAY, 2, HALF_HOUR))  # a read never restarts the twelve hours
DEEPSEEK = (Life(2 * HOUR, 1, 2 * HOUR),)  # «a few hours to a few days», free to write; two hours is the careful guess


def lives(model):
    return CLAUDE if model.startswith("claude") else OPENAI if model.startswith("gpt") else DEEPSEEK


def dollars(model, input=0, cached=0, write=0, output=0, write_hour=0):
    """``input`` is only the part that was neither read from the cache nor written to it. ``write_hour`` is what was
    written for the provider's longer lifetime: an hour on Claude, twelve on OpenAI."""
    p = PRICES[model]
    most, times = LONG_PROMPT.get(model, (float("inf"), 1))
    written = write + write_hour * lives(model)[-1].times
    raw = input * p.input + cached * p.cached + written * (p.write or p.input) + output * p.output
    return raw * (times if input + cached + write + write_hour > most else 1) / 1_000_000


def lifetime(times, now, model):
    """The lifetime that would have been the cheapest over these calls, in seconds; 0 = marking costs more than it
    saves. ``times`` are the last calls that sent the same prefix, oldest first."""
    p, sold = PRICES[model], lives(model)
    if len(times) < 3:
        return sold[0].seconds
    calls = [*times[1:], now]
    best, least = 0, len(calls) * p.input
    for life in sold:
        paid, until = 0, times[0] + life.seconds
        for at in calls:
            if at < until:
                paid, until = paid + p.cached, max(until, at + life.renews)
            else:
                paid, until = paid + (p.write or p.input) * life.times, at + life.seconds
        if paid < least:
            best, least = life.seconds, paid
    return best


def steady(per_day, model):
    """{lifetime: what a token of the prefix costs a call} when customers arrive at random over the day, so also the
    calls that come too late are counted."""
    p, gap = PRICES[model], 86_400 / max(per_day, 1)
    out = {0: p.input}
    for life in lives(model):
        late = math.exp(-life.renews / gap)  # nobody came while a read kept it alive
        if life.renews < life.seconds:  # the entry also ends by its own clock, however many read it
            late /= 1 + late * (life.seconds - life.renews) / gap
        out[life.seconds] = (1 - late) * p.cached + late * (p.write or p.input) * life.times
    return out


def kept_warm(per_day, model):
    """What a token of the prefix costs a call when a request without an answer renews the longest lifetime each time
    nobody came: one more read for every lifetime that passes empty, and no late call ever writes again. Only Claude's
    documentation describes such a request at the price of a read, so use it there."""
    life, gap = lives(model)[-1], 86_400 / max(per_day, 1)
    return PRICES[model].cached / (1 - math.exp(-life.renews / gap))


def renewals_worth(model):
    """How many empty renewals in a row cost as much as one new write. After that many, let it go."""
    p, life = PRICES[model], lives(model)[-1]
    return int(((p.write or p.input) * life.times - p.cached) / p.cached)


def health(row):
    """(share of the input read from the cache, tokens read for each one written, what to look at or "")."""
    whole = row["input"] + row["cached"] + row["write"]
    share = row["cached"] / whole if whole else 0.0
    each = row["cached"] / row["write"] if row["write"] else float("inf") if row["cached"] else 0.0
    if row["answers"] < 20:
        return share, each, ""
    if not row["cached"]:
        return share, each, "nothing is read: the prefix moves, is too short, or has no mark"
    if each < 1:
        return share, each, "more is written than read: a mark stands on something that changes, or its lifetime is too short"
    return share, each, ""


class Ledger:
    """One row for every answer, also the free ones: without them nobody sees what the cache saved."""

    def __init__(self, path=":memory:", clock=time.time):
        self.clock, self.db = clock, sqlite3.connect(path)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS calls (at INTEGER NOT NULL, shop TEXT NOT NULL, model TEXT NOT NULL,"
            " source TEXT NOT NULL, input INTEGER, cached INTEGER, write INTEGER, output INTEGER, micro INTEGER NOT NULL)"
        )

    def add(self, shop, model, source, usage=None):
        u = usage or {}
        micro = -(-round(dollars(model, **u) * 10_000_000) // 10) if u else 0  # millionths of a dollar, rounded up
        paid = u.get("write", 0) + u.get("write_hour", 0)
        self.db.execute(
            "INSERT INTO calls VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (int(self.clock()), shop, model, source, u.get("input", 0), u.get("cached", 0), paid, u.get("output", 0), micro),
        )
        self.db.commit()

    def recent(self, model, shop=None):
        """When the model was last really called: by one shop, or by all of them for the part they share."""
        rows = self.db.execute(
            "SELECT at FROM calls WHERE source = 'model' AND model = ? AND (? IS NULL OR shop = ?) ORDER BY at DESC LIMIT ?",
            (model, shop, shop, RECENT),
        )
        return [r[0] for r in rows][::-1]

    def lifetimes(self, shop, model, messages):
        """{message index: seconds} for the marked messages. A longer one never follows a shorter one: the provider
        refuses that order."""
        now, by_scope, out, longest = int(self.clock()), {}, {}, 0
        for scope in {m["cache"] for m in messages if "cache" in m}:
            by_scope[scope] = lifetime(self.recent(model, None if scope == "all" else shop), now, model)
        for index in reversed(range(len(messages))):
            if seconds := by_scope.get(messages[index].get("cache"), 0):
                longest = max(longest, seconds)
                out[index] = longest
        return out

    def summary(self, since=0):
        return {
            source: {"answers": n, "input": i, "cached": c, "write": w, "output": o, "dollars": m / 1_000_000}
            for source, n, i, c, w, o, m in self.db.execute(
                "SELECT source, COUNT(*), SUM(input), SUM(cached), SUM(write), SUM(output), SUM(micro) FROM calls"
                " WHERE at >= ? GROUP BY source", (since,))
        }  # fmt: skip
