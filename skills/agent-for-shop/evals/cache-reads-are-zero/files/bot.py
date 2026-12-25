import datetime
import json

import anthropic

client = anthropic.Anthropic()

RULES = """
You are the support agent of the shop. Answer only from the facts below, in Persian, briefly.
Never invent a price, a stock level or the state of an order. If you are not sure, say a colleague will check it.
""" * 12


def products(db):
    rows = db.execute("SELECT id, name, price, tags FROM products WHERE available = 1").fetchall()
    return json.dumps([{"name": n, "price": p, "tags": list(set(t.split(",")))} for _, n, p, t in rows], ensure_ascii=False)


def answer(db, customer, question):
    system = (
        f"Now: {datetime.datetime.now().isoformat()}\n"
        f"Customer: {customer['name']} (balance {customer['balance']})\n"
        + RULES
        + "Products:\n"
        + products(db)
    )
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=400,
        system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": question}],
    )
    return "".join(b.text for b in response.content if b.type == "text")
