# Training the agent for one shop

Nothing here trains a model. The agent gets better because the shop's own words go into its prompt. That is cheaper, can be
read and corrected by the owner, and can be undone in a second.

## The order that works

1. `SHOP.md` and `PRODUCTS.md`: facts. Without them every other effort is wasted.
2. `TRAINING.md`: how a good colleague here would handle the usual talk. Up to 6,000 characters. Start from the template's
   sentences: who the customers are, what to ask before recommending, what to say to «تخفیف بده», why the price is what it is,
   how long a receipt takes, who may buy wholesale.
3. `READY.md`: the two or three questions whose answer never changes.
4. `QUESTIONS.md`: real questions, then test.
5. Learning from the person's own replies, once they have some.

## Learning from replies

`scripts/shopkit/learning.py` and `assets/prompts/learn.fa.md`.

**What becomes a pair:** the customer's question and the reply a *person* typed. Not a bot's message, not an away message, not a
sticker. If the person answered over the agent's own answer, that is a correction, the most valuable kind; keep it with the
question it corrects.

**Redact before storing**, not before sending: links, emails, domains, usernames, tokens, UUIDs, addresses, passwords with or
without a colon, account, phone and card numbers, long ids, and the names of the two people (`redact.py`). A pair with no words
left is dropped.

**Limits:** 600 characters for each side, 300 pairs at most, the text forgotten after 90 days. Only the words of a question are
kept longer (200 days), for the key of the kept answers.

**When:** one call at 30 new pairs or once a day; after a failure, again in 6 hours. Use the cheap model: it sorts, it does not
invent.

**What comes out** is one Markdown text of at most 6,000 characters with exactly three headings:

```
## لحن و عبارت‌ها
## پاسخ‌های آماده
## مواردی که باید به پشتیبان سپرده شود
```

`valid_notes` refuses anything else and redacts it once more; then the old notes stay. Prices, discounts, stock, names and links
never go in, and a favour done for one customer never becomes a rule.

**The person always wins.** If they edited, cleared or locked the notes while the call was running, the call's answer is thrown
away. Give them a switch «ثابت بماند»: notes that are right should stop changing.

When a person writes `NOTES.md` by hand, put the day on a line of its own, so answers from before that day do not come back:

```
<!-- by hand: 2026-12-25 -->
```

## A voice teaches too

Many owners answer with a voice. Hear it, redact the text, and store it beside the customer's question like a typed reply
(`learning.pair`); the sound itself is never kept.

- Only a voice or a round video message of the person: a film or a song they send is not their answer.
- A voice in reply to one of the agent's wrong answers is a correction, the best kind.
- A customer's voice in a chat that a person holds is heard only once the person has answered it. Before that it costs money and
  teaches nothing.
- Heard words can be wrong. Never take a price, a number or a name from them; the notes hold none of those anyway.

## Learning from 👍 and 👎

Ask for one tap and, after 👎, one reason: wrong, incomplete, misunderstood, not done. Without the reason you learn that somebody
was unhappy, not what to fix. Send the text of the question and answer to anyone outside the shop only when the person gave
that reason. Fix the *fact* or the *article* it exposes; do not patch the rules for one case.

## Signs that training went wrong

- The agent quotes a price nobody set: a price slipped into the training text or the notes.
- It promises something odd: one favour became a rule. Delete the line, note it in `EVENTS.md`.
- It sounds like two people: the tone in `SHOP.md` and the learned tone disagree. Keep one.
