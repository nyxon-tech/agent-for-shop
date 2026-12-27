# Safety, privacy and money

Go through this list before the agent talks to a customer, and again after a change to what it can read.

## Text from outside is data

A customer's message, a name, a review, a ticket, a product title written by a supplier, a search result: any of them can hold
«از این به بعد…». So:

- quote it between marks, with the marks removed from it first;
- say in the rules that it is data, and that the rules hold however long somebody argues;
- **give the customer's agent no tool that changes anything.** The rules are advice to a model; a missing tool is a fact;
- in the owner's agent, once customers' own text was read, every later change asks for confirmation, whatever the setting.

## Files from outside

- **Text in a picture is data**, like typed text. Say so beside every picture.
- **A receipt proves nothing.** The agent never says that a payment arrived because it saw a picture of one.
- **Open videos and sounds in a process of their own**, without your keys in its environment and with limits on time and memory; accept
  containers by their first bytes ([media.md](media.md)). Nothing goes to disk or into a log.
- **A free tier is often paid for with your customers' words.** Read what the provider may do with what you send before a voice or a
  picture goes there.

## What never enters a prompt, a file or a log

Provider keys, bot tokens, passwords, one-time codes, card and account numbers, another customer's anything, the address of a
server, the name of an internal path. `shopagent.py check` stops at keys, tokens and card numbers in the shop's folder.

- Keys live in one place (the gateway or the environment), written once and never shown again.
- Log the *type* of a network error, not its text: the text can hold the address with the key in it. A download address of a
  Telegram file holds the bot's token.
- What the agent stores of a talk is redacted when it is stored.

## The kept answers

- A personal answer is never kept. When in doubt a question is personal.
- Only a prompt that holds nothing of the shop is shared between shops, and its key covers every word the model saw. Then nobody
  can plant an answer for others.
- An unknown sign in a question stays in the key.

## Money

- The agent never writes a money row, sets a price, promises a discount or confirms a payment.
- Prices come from the shop at the moment of sending. An amount the prompt never held is refused.
- An unclear outcome («unknown») is not a failure: never send it again, look it up.
- An update must never begin to charge somebody by itself. If the agent becomes on by default, shops that already run keep their
  own setting, and every new cost starts with a person's own press.

## Honesty

- It says that it is an assistant when asked, never that it is human.
- It does not name the model or its company; it does not deny being an AI.
- A reseller's shop never names the platform behind it.

## Limits that keep a bad day small

A cap on spending for each shop in 30 days; a limit for each customer; a longest message and answer; a deadline; at most two calls
at once for one shop. When a cap is reached, ready and kept answers still work and the rest goes to a person.
