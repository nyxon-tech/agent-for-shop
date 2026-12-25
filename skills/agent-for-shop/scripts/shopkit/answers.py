"""Answers kept so the same question is not paid for twice.

The key is the WHOLE prompt with only the question loosened. A changed price, note or notice is another prompt, so
an old answer can never outlive the facts it was made from, and nothing has to be cleared by hand. An answer
therefore has no age: it goes when nobody asked for it in 180 days.
"""

import hashlib
import json
import re
import sqlite3
import time

from .text import normal

DAY = 86_400
UNUSED = 180 * DAY
_GAVE_UP = re.compile(r"\[+\s*(?:HUMAN|TOOLS)\s*\]+", re.I)


def key(shop, scope, model, messages, question, **limits):
    """``scope``: "shop", or "all" for a prompt that holds nothing of the shop. ``limits`` is whatever else shapes
    the answer (effort, longest size). A message's own ``key`` stands for its content, and only inside one shop."""
    kept = []
    for m in messages:
        if "key" in m and scope == "shop":
            kept.append({"role": m["role"], "key": m["key"]})
        else:
            kept.append({"role": m["role"], "content": m["content"]})
    last = messages[-1]
    if question and question in last["content"]:
        around = last["content"].rpartition(question)[::2]
        kept[-1] = {"role": "user", "content": around, "question": normal(question) or question}
    raw = json.dumps([scope, "" if scope == "all" else shop, model, limits, kept], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()


class Answers:
    def __init__(self, path=":memory:", clock=time.time):
        self.clock, self.db = clock, sqlite3.connect(path)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS answers (key TEXT PRIMARY KEY, text TEXT NOT NULL, scope TEXT NOT NULL,"
            " created_at INTEGER NOT NULL, used_at INTEGER NOT NULL, hits INTEGER NOT NULL DEFAULT 0)"
        )

    def find(self, cache_key):
        now = int(self.clock())
        row = self.db.execute("SELECT text, created_at, used_at FROM answers WHERE key = ?", (cache_key,)).fetchone()
        if not row or row[2] < now - UNUSED:
            return None
        if row[1] < now - DAY and _GAVE_UP.search(row[0]):  # one that gave up is tried again the next day
            return None
        self.db.execute("UPDATE answers SET hits = hits + 1, used_at = ? WHERE key = ?", (now, cache_key))
        self.db.commit()
        return row[0]

    def keep(self, cache_key, scope, text):
        now = int(self.clock())
        self.db.execute("DELETE FROM answers WHERE used_at < ?", (now - UNUSED,))
        self.db.execute("INSERT OR REPLACE INTO answers VALUES (?, ?, ?, ?, ?, 0)", (cache_key, text, scope, now, now))
        self.db.commit()

    def stats(self):
        return {s: (n, h) for s, n, h in self.db.execute("SELECT scope, COUNT(*), SUM(hits) FROM answers GROUP BY scope")}
