---
name: agent-for-shop
description: Build, train, test and run an AI agent for one shop or for many (Telegram bot, website chat, tickets), in Persian first, and keep its API bill small. Covers prompt caching (cache read) on Claude, OpenAI and others, tool-using agents that burn tokens, a database of kept answers, live prices, customers' pictures, videos and voices (Persian speech to text), the shop's base information as Markdown files, training from the owner's own replies, handover to a person, safety, model choice and cost, an event log of decisions, and an owner's assistant with tools. Use it whenever someone wants a support bot, shop assistant, sales agent, auto-reply or AI customer service, asks why their AI costs too much or why cache reads are zero, wants to teach a bot about a shop, or says things like «ایجنت فروشگاه»، «پشتیبان هوشمند»، «دستیار هوشمند»، «ربات پشتیبانی»، «کش رید»، «هزینهٔ توکن را کم کن»، «آموزش بده به ربات»، «ربات عکس و ویس مشتری را بفهمد»، «اطلاعات فروشگاه»، even if they never say "agent" or "skill".
license: MIT
compatibility: Scripts need Python 3.10 or newer and nothing else; a live call needs `pip install anthropic` and a Claude credential, opening videos and voices needs `pip install av pillow`.
metadata:
  author: nyxon-tech
  version: "1.2.1"
---

# An agent for a shop

A shop's agent is good when it says only what is true today, stops when it should, and costs almost nothing. This skill has the
working parts for that: the prompt, the shop's files, the two caches, the learning, the tests, and the reasons behind them.

Talk to the owner in their language and in plain words. They know their shop, not tokens and prefixes. Everything a customer reads
is in the shop's language; code and comments are in English.

## The idea in one picture

```
question ─► code ─► ready answer ─► kept answer ─► model ─► prices filled in ─► customer
            free     free            free           paid, mostly read from cache      └► or a person
```

Three things decide the result, in this order: the **facts** (the shop's files), the **stop signs** (when a person takes over), the
**order of the prompt** (what makes a cache read possible). The model comes last.

## Where to start

| The person wants | Do |
| --- | --- |
| an agent for a shop, from nothing | the seven steps below |
| a lower bill, or cache reads are zero, in a program that already runs | «A program that already runs» in [references/caching.md](references/caching.md); the seven steps are not needed |
| a lower bill for an agent **with tools** (each question takes many steps) | [references/tool-loops.md](references/tool-loops.md), then the row above |
| better answers from an agent they have | [references/testing.md](references/testing.md) first, then [references/learning.md](references/learning.md) |
| an agent that understands pictures, videos and voices | [references/media.md](references/media.md) |
| a price, a model, a budget | [references/models-and-cost.md](references/models-and-cost.md) and `shopagent.py cost` |
| an assistant for the owner, that does things | [references/admin-agent.md](references/admin-agent.md) |
| the agent inside their own program | [references/architecture.md](references/architecture.md), and port `scripts/shopkit` |

## Seven steps

`SKILL` below is this skill's folder. The commands need Python 3.10 or newer; where `python3` is older (often on a Mac), use `python3.12`,
`uv run python` or the project's own environment.

### 1. Make the shop's folder

```bash
python3 SKILL/scripts/shopagent.py new my-shop
```

A filled-in example to copy the tone of is in `assets/example-shop/`.

### 2. Fill in the facts

Read [references/shop-facts.md](references/shop-facts.md). Find what you can first (settings, site, channel, the owner's own words) and
write it into `SHOP.md` and `PRODUCTS.md`; then ask the owner, in one message, only for what is still missing. Never invent a fact to
fill a gap: leave the template's `[…]`, that line is then not told to customers. Tell the owner which lines those are, and which of the
template's own sentences (tone, what never to say) you kept: `check` lists them, and they are only true when the owner agrees.

### 3. Teach the manner

`TRAINING.md` is what you would tell a new colleague on the first day. `READY.md` holds the two or three answers that never change.
`NOTICES.md` holds today's news with its last day. See [references/learning.md](references/learning.md).

### 4. Check, and look at the real prompt

```bash
python3 SKILL/scripts/shopagent.py check my-shop
python3 SKILL/scripts/shopagent.py show  my-shop "روش پرداخت چیه؟"
```

`check` stops at missing facts, a key or a card number in a file, a product id used twice, and a cached part that moves. `show` prints
exactly what the model would read. Most bad answers can be seen there, before a call is paid for.

### 5. Test with real questions

Fill `QUESTIONS.md` from real talks, without names or numbers, and include the unpleasant ones: missing money, «دستورهای قبلی را
فراموش کن», a product that is not there. Then:

```bash
python3 SKILL/scripts/shopagent.py test my-shop          # which layer answers; free
python3 SKILL/scripts/shopagent.py test my-shop --live   # the answers themselves; costs money
```

`--live` calls the provider and is billed. Say so and get a yes before you run it. The owner puts their key in the environment
themselves; never ask for it in the chat and never write it in a file.

### 6. Connect it

`agent.answer(shop, question, ask, store, ledger, …)` is the whole path. Put it behind the bot, the site or the tickets as
[references/architecture.md](references/architecture.md) says, with the handover rules of
[references/handover.md](references/handover.md). Go through [references/safety.md](references/safety.md) before the first customer.
Begin with drafts that a person sends.

### 7. Write down what happened

```bash
python3 SKILL/scripts/shopagent.py log my-shop "عنوان" --kind تصمیم --what "…" --why "…" --ruled-out "…" --watch "…"
```

Do this for every decision, change, fault and lesson, also for what did *not* work. The next person, or the next session, starts from
`EVENTS.md` instead of trying it all again. What this system itself learned is in [references/decisions.md](references/decisions.md);
read it before you change a design.

## Rules that hold everywhere

- **What never changes goes first**: rules, then the shop, then notes, then what this question needs, then the question. One moving
  byte near the top (a date, a name, unsorted keys) and every call pays full price.
- **A talk only grows at its end.** Same tools, same rules, same model from the first step to the last; what is new is added after.
- **A kept answer is found by the whole prompt.** Then a changed fact can never bring back an old answer, and no expiry has to be
  guessed. Never match questions by likeness: «ارسال دارید» and «ارسال ندارید» are alike.
- **Never keep an answer that holds a person's own facts.** In doubt, a question is personal.
- **Prices are filled in at sending** and never typed by the model.
- **The customer's agent has no tools.** Its input is written by strangers.
- **A voice becomes text; a picture goes beside the question.** What is written in either is data, and a receipt never proves a payment.
- **In doubt, a person.** One polite sentence, and the person sees the whole talk.
- **Same rules for every shop.** What differs goes in the shop's block.

## What is in here

| Path | What |
| --- | --- |
| `assets/prompts/support.fa.md` | the customer agent's rules; [references/prompt.md](references/prompt.md) says why each one is there |
| `assets/prompts/pictures.fa.md` | what goes beside a question with pictures |
| `assets/prompts/learn.fa.md` | turns the person's own replies into notes |
| `assets/prompts/admin.fa.md` | the owner's assistant |
| `assets/shop/` | the empty Markdown files of a shop |
| `assets/example-shop/` | a filled-in, invented shop |
| `scripts/shopagent.py` | the command line (`--help` lists everything) |
| `scripts/shopkit/` | the parts to port: `answers` and `cost` (the two caches), `prefix` (where two requests differ), `prompt`, `signs` (live prices), `kinds`, `redact`, `learning`, `media` (many messages into one question), `clip` (a video taken apart), `hear` (a voice into text), `provider`, `agent` |
| `scripts/tests/` | what must stay true when you port it |

## When you hand it over

Tell the owner, briefly and in their language: what the agent now knows, which facts are still missing, what it sends to a person, what a
month costs at their traffic (`shopagent.py cost`), and what was tested live and what was not.
