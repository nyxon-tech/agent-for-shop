# The path of one question

Read this first when you connect the agent to a real shop (a Telegram bot, a website chat, a ticket desk).

```
customer's message
  │ links in it become [لینک]
  ▼
1 code            greeting, thanks, «تو کی هستی؟»                       free, instant
2 ready answer    the shop's own fixed answer, whole message matches    free, instant
3 kept answer     the same prompt was answered before                   free, a database read
4 model           the prompt is built from today's facts                paid; most of it read from the provider's cache
  ▼
finish            prices filled in, name filled in, signs taken out
  ▼
customer          or a person, when the answer says [[HUMAN]] or anything failed
```

`scripts/shopkit/agent.py` is this path in one function (`answer`). Each layer may only pass a message on, never guess:
a greeting with one more word in it («سلام قیمت؟») is not a greeting.

## Who holds what

| Part | Holds | Never holds |
| --- | --- | --- |
| The shop (bot, site) | its facts, its people's texts, the conversation, the learned pairs | the provider's key |
| The gateway (one for all shops) | keys, models, prices, the kept answers, the ledger | a customer's name or number |
| The provider | the prompt prefix, for minutes | |

With one shop, both parts can be one program. With several, build the gateway: one place to change a model, to
read what was spent and to stop everything. See [models-and-cost.md](models-and-cost.md).

## What the agent may do

The customer's agent **does nothing**. It reads and explains; it cannot order, refund, cancel or change. A text that
arrives from outside can always contain an instruction, so the safest agent is one with no tool to misuse. Acting
belongs to the owner's agent, behind permissions and confirmation cards: [admin-agent.md](admin-agent.md).

## Rules for the code around it

- **Never slow down selling.** The model is called from a small bounded pool (2 workers, 6 waiting is enough for a
  shop). When it is full, the customer gets the menu or a person at once.
- **No retry loop.** One retry for a dropped connection or a short 429/503, then a person. A shop that retries for ever
  pays for ever.
- **A deadline** on every call (60 to 90 seconds), and a check after the answer returns: did a person take the
  conversation, or did the customer write again while the model was thinking? Then drop the answer.
- **Every part of the facts stands alone.** If reading the wallet fails, the answer goes without the wallet, and says it
  has to be checked. One broken table must not silence the agent.
- **Remember the last good state** of settings that come from another server (a minute fresh, ten minutes when it is
  unreachable), so a short outage does not switch the agent off in every shop.
- **Customers write one question in several messages.** Wait about six seconds after the last one, then answer once.
- **Pictures, videos and voices** join this path as words and pictures, from a pool of their own: [media.md](media.md).
