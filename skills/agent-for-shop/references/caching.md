# The two caches

- [They are two different things](#they-are-two-different-things)
- [The provider's cache (cache read)](#the-providers-cache-cache-read)
- [Each provider in numbers](#each-provider-in-numbers)
- [Keeping it warm](#keeping-it-warm)
- [The kept answers](#the-kept-answers)
- [Live prices inside a kept answer](#live-prices-inside-a-kept-answer)
- [A program that already runs, and reads nothing](#a-program-that-already-runs-and-reads-nothing)
- [What was tried and ruled out](#what-was-tried-and-ruled-out)
- [Proving that it works](#proving-that-it-works)

## They are two different things

| | Provider's prompt cache | Our kept answers |
| --- | --- | --- |
| Saves | most of the input price of a call | the whole call |
| Where | at the provider | our own database |
| Lives | 5 minutes or 1 hour, renewed by every read | until a fact it hangs on changes |
| Works when | the prompt *begins* with the same bytes | the *whole* prompt is the same, the question loosened |
| Needs | the right order of the prompt | a key that covers everything the model saw |
| Can it be wrong? | never, the model still answers | only if something the model saw is missing from the key |

Build the first one always. It costs an ordering decision and some marks. Build the second as soon as customers repeat
themselves, which in a shop is the first day.

## The provider's cache (cache read)

**It is a prefix match.** The provider can reuse a prompt up to the first byte that differs. Tools come first, then
the system blocks, then the messages. So the order is the whole of the saving:

```
1  rules                        the same for every shop           mark: all
2  this shop's block            facts, catalogue, tone, notices   mark: shop
3  learned notes                                                  mark: shop
4  what this question needs     an article, the customer's facts  no mark
5  the last turns
6  the question
```

**What breaks it, always by accident:**
- a date, a clock, a request id or a user's name in the rules («امروز شنبه است» makes one cache per day, a clock makes
  none at all);
- JSON or a set written in a different order each time; sort the keys;
- a sentence added to the rules only for some shops or some customers;
- a list of tools that depends on who is asking: send every tool to everybody and refuse at the call;
- another model, and on Claude another top-level effort (it forgets the messages part);
- an old turn that is cut, shortened or written again. A talk may only grow at its end.

What differs goes *after* the shared part. Advice about one operation goes in that operation's own result, not in the
rules.

For an agent with tools, whose own steps are most of the bill, read [tool-loops.md](tool-loops.md) too.

## Each provider in numbers

**Claude** (read from the documentation on 2026-12-26; check before you rely on them):

| | |
| --- | --- |
| Mark | `"cache_control": {"type": "ephemeral"}` on the last block that is the same; `"ttl": "1h"` for an hour |
| Marks in one request | 4 at most; a longer lifetime must stand before a shorter one |
| Shortest prefix | 512 tokens on Haiku 5.5, Sonnet 5.6/5.5 and Opus 5.6/5.5/5; 1,024 on Sonnet 5 and 4.6; 4,096 on Haiku 4.5. Below it nothing is cached and no error is given |
| Write | 1.25 times the input price for 5 minutes, 2 times for 1 hour |
| Read | 0.1 times on Haiku 5.5; 0.05 times on Sonnet 5.6 and Opus 5.6 |
| Worth it after | one read for 5 minutes, two reads for an hour |
| Renewal | every read starts the lifetime again, free; it counts from the *start* of a request, so a four-minute answer leaves one minute |
| When it can be read | once the first response begins; ten requests sent at the same moment all pay a write |
| Lookback | 20 positions before a mark; in a long tool loop, mark again |
| Warming up | a request with `max_tokens: 0` writes or renews the prefix and answers nothing (`provider.claude_renewal`); not with `stream`, a JSON format or batches |
| Which part moved | send `diagnostics: {"previous_message_id": …}` with every request (`null` the first time); the answer names `model_changed`, `tools_changed`, `system_changed` or `messages_changed` |
| Who shares it | one workspace; two keys in two workspaces pay two writes |

Put no mark on the one-off question: it pays a write that nobody reads. The automatic mark (`cache_control` at the top of
the request) is for a growing conversation or a tool loop, where the next call really does send the same turns again.

**OpenAI, GPT-5.6 and later** (guide and price page read on 2026-12-26, names checked in the `openai` SDK 3.76.1; `provider.openai_request`):

| | |
| --- | --- |
| Mark | by itself at the end of the latest message, or your own: `"prompt_cache_breakpoint": {"mode": "explicit"}` on a content block, 4 written in one request |
| Take the explicit mode | `"prompt_cache_options": {"mode": "explicit"}`. Left to itself it also writes the customer's one-off question, at 1.25 times the price |
| Shortest prefix | 1,024 tokens: a prompt that is cached on Claude may be too short here |
| Lifetime | `"ttl": "30m"`, or `"12h"` in the Responses API |
| Write | 1.25 times for 30 minutes, 2.5 times for 12 hours |
| Read | 0.1 times on Luna; 0.05 times on GPT-6.1 Terra, 6.1/6.2 Sol, 6.2/6.3 Astra |
| Renewal | a read gives at least 30 more minutes; it never restarts the 12 hours |
| Rules go in | the first `developer` message. A mark cannot stand in `instructions`, and that text is billed whole every time |
| Warming up | `"prompt_cache_options": {"prewarm": true}`, billed as a write |
| Which part moved | `prompt_cache_options.comparison_response_id`, answered in `prompt_cache_diagnostics`; and a dashboard |
| Older models | no price for a write, no marks; `prompt_cache_key` keeps equal prefixes on one machine, up to about 15 requests a minute for a key |

**The others**, all by themselves and without marks:

| | Shortest | Lives | Read | Watch out |
| --- | --- | --- | --- | --- |
| DeepSeek | not said | a few hours to a few days | about 0.02 to 0.03 times | half price outside the peak hours (01–04 and 06–10 UTC on working days); usage in `prompt_cache_hit_tokens` |
| Gemini | 2,048 or 4,096 tokens | not said | see its price page | a shop's prompt is often too short; on Gemini 4 a turn that adds under 2,050 tokens pays again for the last 2,050 |
| OpenRouter | the provider's own | the provider's own | the provider's own | send a `session_id`, or a call may land at another provider that has nothing kept; `provider.order` switches that off |

The order above serves all of them; only the marks and the lifetimes differ.

**The short lifetime or the long one?** Do not guess; replay the traffic. `cost.lifetime` takes the last 20 calls that sent this
prefix and works out what no cache and each lifetime of this provider would have cost, then takes the cheapest. On Claude:

- a call every minute: 5 minutes, because every read renews it;
- a call every 20 minutes: 1 hour;
- a call every two hours: no mark at all, a write each time costs more than it saves.

Before there is traffic to replay, take **one hour** for a single shop. Customers arrive at random, not on a clock: with 300 calls a day
the average gap is under five minutes, and still more than a third of the calls come too late for a five-minute entry. Under about 18
calls a day, put no mark, or keep it warm (below). `shopagent.py cost --per-day N` does this sum and names the lifetime.

Do it per part: the rules are sent by every shop and stay warm by everybody's traffic, a small shop's own block may not.

## Keeping it warm

On Claude a renewal costs one read, and a miss costs a whole write. So a quiet shop is better off with the hour and a small request
that renews it when nobody came for 50 minutes, than with no mark:

| A prefix of 27,000 tokens on Sonnet 5.6, 20 calls a day | dollars a month, the whole call |
| --- | ---: |
| no cache | 39.00 |
| 1 hour, late calls write again | 35.68 |
| 1 hour, kept warm | 9.47 |

`shopagent.py cost` shows it as «+ warm»; `cost.kept_warm` was compared with replayed random traffic and agrees within 5%.

- Send `provider.claude_renewal(request)` with the same model, effort, system text and marks as the real calls. Another effort warms
  another cache.
- Count from the last call that used the prefix, not by the clock: a busy hour needs no renewal.
- Stop when it is no longer worth it: `cost.renewals_worth(model)` says how many empty hours cost as much as one write (19 on Haiku 5.5,
  39 on Sonnet 5.6). So through the night yes, through a holiday no.
- Each different prefix needs its own. The prompt with live prices, with real numbers and for «how to» questions are three.
- **Do the sum first.** For a customer agent of 3,000 tokens on Haiku this is cents a month; leave it out. It is for a big prefix on a
  dearer model, which means the owner's agent.
- On OpenAI take 12 hours instead. DeepSeek keeps it for hours by itself.

## The kept answers

`scripts/shopkit/answers.py`.

**The key is the whole prompt.** Rules, shop, products, notes, notices, model, effort, longest answer: all of it hashed.
Only the question itself is loosened first. Then:

- the owner changes a price, a rule or a notice → the prompt is another one → the old answer can no longer be found;
- the owner changes it back → the old answer is found again, still right;
- nothing has to be cleared by hand, and no expiry date has to be guessed.

That is why an answer has **no age**. It is removed only when nobody asked for it in 180 days. One exception: an answer
that gave up (`[[HUMAN]]`) is tried again after a day, because the missing fact may have been added somewhere else.

**How the question is loosened** (`text.normal`): Arabic letters to Persian, any digits to Latin, half-space and
stretched letters, ordinary punctuation, listed emoji, and politeness («سلام»، «لطفا»، «ممنون»). The words and their order
stay. Two rules came out of review and are easy to break:

- *A word that could change the meaning is never politeness.* «ارسال دارید» and «ارسال ندارید» stay apart.
- *An unknown sign stays in the key.* The model reads invisible Unicode tags and Braille. If the key drops them, somebody
  can hide a sentence behind an innocent question and plant the answer that every later customer gets.

**What may be kept:**

| Kind (`kinds.py`) | Example | Kept |
| --- | --- | --- |
| HOWTO, and the prompt holds nothing of the shop | «چطور نصب کنم» | for every shop |
| GENERAL | «روش پرداخت چیه» | for this shop |
| PERSONAL, or anything with history | «سفارشم کجاست» | never, once it brought the person's facts |

When in doubt a message is PERSONAL. That costs one more call and is never wrong.

Keep an answer only when the provider says it is finished, it has text and no tool call. A hit costs the shop nothing,
so it also passes when the monthly cap is full. If the database is busy, give the answer and skip the counting.

**Learned notes would throw everything away** each time one line is learned. So the notes message carries a smaller key
(`prompt.about`): only the note lines that share a word with the question, plus when a correction near it was last
learned. Notes a person wrote by hand count whole. Only answers kept for one shop may use such a smaller key; what every
shop shares is keyed by every word.

*Watch out:* learned corrections must be remembered longer than an unused answer lives (200 days against 180), or the answer
from before the correction comes back.

## Live prices inside a kept answer

`scripts/shopkit/signs.py`. The catalogue the model reads says `[[P12]]` where the price would be, rule 14 tells it to copy
the sign, and the price of this moment is written there at every sending. A new price then costs nothing.

- A question that compares or counts («ارزون‌ترین»، «با ۵۰۰ هزار تومن چی بگیرم») gets the real numbers; the model cannot
  weigh signs.
- An answer that names an amount the prompt never held is thrown away and asked once more with the numbers. Small models
  do invent prices.
- An id is never given to another product. A sign nobody knows becomes «قیمت روز در فروشگاه».

The same trick keeps the rules identical for every shop: `[[ME]]` is the agent's name, `[[OFF]]` the polite refusal.

## A program that already runs, and reads nothing

Somebody else's code, `cache_read_input_tokens` always 0, or a bill nobody understands. In this order:

1. **Is it the cache at all?** Multiply before you look: calls a day × tokens × price (`shopagent.py cost` with their numbers). A few
   hundred small calls a day on a small model cost a few dollars a month, with or without a cache. When the bill is far above the sum, look
   for more calls than expected (retries, another program on the same key), another model than the code says, a prompt over 100,000
   tokens (five times the price on Haiku 5.5), or long answers and thinking.
2. **Read how the prompt is put together and list every byte that can differ between two calls**, from the top: clocks and dates, ids,
   the customer's name or balance, `set()` or a query without `ORDER BY`, JSON without sorted keys, `if` lines, the tool list.
3. **Split the system text**: what is the same first, as its own block with the mark; the rest in a block after it, or in the message. Move,
   don't delete: the model still needs the customer's facts.
4. **Prove it without a call.** Replace the client with a stub that writes the request's JSON to a file, build it for two customers at two
   times (and in two processes, for `set()`), and let the command find the place:

   ```bash
   python3 scripts/shopagent.py prefix first.json second.json third.json
   ```

   It reads tools, system and messages in the provider's order, shows the first byte that differs, names the usual cause (a clock, a date,
   an id, unsorted keys, a moved tool) and says which marks are lost. It ends with 1 when one is, so it can stand in their tests. Bodies
   hold customers' words: keep the files out of git and delete them.
5. **Say what it saves** with `never read` against `cached` in `shopagent.py cost`. A mark that never hits is dearer than no mark: every
   call pays the write.
6. **Look at `max_tokens` while you are there.** Haiku 5.5 thinks by default and the thinking counts, so 400 cuts answers short; see
   [models-and-cost.md](models-and-cost.md).
7. Ask them to print `response.usage` for two calls within the lifetime. Until that shows a read above zero, say that it is not
   confirmed.

## What was tried and ruled out

- **Seven days and one day as an answer's age.** It protected nothing the key did not, and threw good answers away.
- **Finding a similar question** by embeddings or likeness. «وصل می‌شود» and «وصل نمی‌شود» are alike and need opposite
  answers. Exact words, loosely typed, or nothing. Others measured it since: in OpenRouter's test «turn *off* two-factor» scored 0.96
  against the answer for «turn *on*», and a strict limit that let nothing wrong through also found only 5 to 27 of 100. In a study of
  November 2026 (arXiv 2611.40702) 0.97 likeness still gave about 5% wrong. What did work there was a loose limit and then a cheap model
  asked «does this answer fit this question, yes or no?». On a model at Haiku's price that check costs about what the answer does, so
  it is only worth a thought when the answering model is a dear one, and never for prices, stock or a person's own matters.
- **Dropping every sign that is not a letter** from the question. That is the planting hole above.
- **Clearing the cache on every update of the program.** The key already covers the rules; an update that does not touch
  them should lose nothing.
- **Prices in ready answers.** They go stale the same week.

## Proving that it works

1. Send the same question twice with the kept answers off. The second response must show `cache_read_input_tokens` above
   zero. Zero on both means the prefix is too short or something in it moves.
2. `total input = cache_read + cache_creation + input_tokens`. A small `input_tokens` is good news, not a small prompt.
3. Keep a test that builds the prompt for two shops' admins and two turns and compares the bytes of the shared part.
   `shopagent.py check` does this for one shop.
4. Watch the share answered free (`shopagent.py usage`): code, ready, kept, model. That number is what the owner feels.
5. **Watch the read share like you watch whether the shop is up.** A cache breaks without an error; only the bill shows it. `usage` prints
   the share of the input that was read and says LOOK when nothing is read, or more is written than read (`cost.health`). Look after every
   change to how the prompt is built. The makers of Claude Code treat a fall of this number as an outage.
