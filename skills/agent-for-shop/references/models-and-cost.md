# Models, prices and the gateway

## Which model

Start with a small one. The answer is already in the prompt; the model has to find it, say it kindly and know when to stop.

| Work | Start with | Move up when |
| --- | --- | --- |
| Answering customers | `claude-haiku-5-5`, effort `low` | it breaks a rule on your own questions: first effort `medium`, then Sonnet |
| Learning notes from replies | `claude-haiku-5-5`, effort `low` | |
| The owner's agent with tools | `claude-sonnet-5-6` | long, many-step jobs |

What matters most for a shop is not how clever a model is but **what it does when it does not know**. On 2026-12-25 a public
benchmark (Artificial Analysis) showed GPT-6 Luna, at Haiku's price, inventing an answer in about 80% of those cases and Haiku 5.5 in
about 40%; GPT-6.1 Terra 77% without thinking and 42% at low effort. No fresh test exists for Persian. So test on your own
`QUESTIONS.md`, with questions whose answer is *not* in the facts.

Haiku 5.5 thinks by default and thinking is billed as output, so leave room in `max_tokens` (1,500 more at low effort, 4,000 at
medium, 8,000 at high). It refuses `temperature` other than the default and `budget_tokens`. A refusal comes back as
`stop_reason: "refusal"`, a normal response: treat it like any unfinished answer and call a person.

## Prices

US dollars for a million tokens. Claude's were read on 2026-12-25 from its price page, OpenAI's and DeepSeek's on 2026-12-26. **They go stale;
read the page again before you quote one.**

| Model | Input | Cache read | Cache write, short | Output |
| --- | --- | --- | --- | --- |
| claude-haiku-5-5 (five times this above 100,000 tokens) | 0.10 | 0.01 | 0.125 | 0.50 |
| claude-sonnet-5-6 | 2.00 | 0.10 | 2.50 | 10.00 |
| claude-opus-5-6 | 4.00 | 0.20 | 5.00 | 20.00 |
| gpt-6-luna | 0.10 | 0.01 | 0.125 | 0.50 |
| gpt-6.1-terra | 1.00 | 0.05 | 1.25 | 5.00 |
| gpt-6.2-sol | 2.00 | 0.10 | 2.50 | 10.00 |
| deepseek-flash | 0.30 | 0.006 | | 1.20 |
| deepseek-v4-pro | 1.32 | 0.044 | | 3.96 |

The short write is for 5 minutes on Claude and 30 minutes on OpenAI. The long one costs 1.6 times that on Claude (1 hour) and 2 times on
OpenAI (12 hours). GPT-6 costs twice as much for input above 272,000 tokens. DeepSeek's are its peak prices; at other hours they are half.

**A real support question** measured about 3,200 to 3,450 tokens in, 2,950 of them cacheable, and about 250 out. An owner's agent
with tools: about 27,000 in and 900 out for one task (an estimate). See what that means for a shop in a month:

```bash
python3 scripts/shopagent.py cost --shared 1500 --own 1450 --rest 350 --output 250 --per-day 200 --kept 0.3
```

**Work that nobody waits for** (learning notes, sorting old talks, trying the test questions) goes through a provider's batch endpoint at
half the price. Never a customer's question.

On a cheap model the output is most of the bill once the input is cached: short answers save more than a shorter prompt.

**Hearing a voice** needs another service (Claude has none) and costs more than the answer: about $0.003 a minute. The comparison, and
what a picture costs, is in [media.md](media.md).

## The gateway, when there is more than one shop

One small service between the shops and the providers. Shops ask for a *task* (support, learn, admin), never for a key.

- **Providers, keys, models and routes** live here. Keys are sealed and write-only. Changing a model for a task is one edit.
- **One wire format** towards the shops (OpenAI's chat messages), converted for Claude. Rebuild every message from known fields;
  never pass a shop's JSON on.
- **Provider addresses** are public https only: an address typed by an admin must not reach your own network.
- **Limits**: 90 seconds, 12 calls at once and 2 for one shop, 80 messages, 20 tools, 400 KB. One retry for a dropped connection or a
  short 429/503.
- **Errors are codes** with a sentence for people: off, no model, cap reached, busy, provider refused the key, timed out. The
  shop shows its own words, never the provider's.
- **A request id** with every call; the same id again is refused, so nothing is billed twice.
- **The ledger**: one row for each answer, also the free ones: input, cache read, cache write, output, cost, source. Money in whole
  millionths of a dollar, rounded up. Whether a row is billable is decided at that moment and written down.
- **A 30-day cap** for each shop, and a markup for each model if you resell.

Show the owner today, yesterday and this month, split by who used it, and how many answers were free. An owner who sees the number
stops asking whether the cache works.
