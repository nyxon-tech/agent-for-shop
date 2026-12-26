# The owner's agent (with tools)

Read this only when the shop also wants an assistant for its *owner*: reports, prices, categories, broadcasts. It is a different
agent from the customer's: another prompt (`assets/prompts/admin.fa.md`), a stronger model, tools and permissions. Never give the
customer's agent these tools «just to read».

## Few tools, the same for everybody

A shop's panel has hundreds of operations. Hundreds of tools would cost tens of thousands of tokens and change with every release.
Seven are enough:

| Tool | Does |
| --- | --- |
| `find_operations(words)` | finds operations by a few words, Persian or English |
| `describe_operation(id)` | the shape of its request, and advice about it |
| `call_operation(id, path, query, body)` | runs it, or puts it on a card |
| `search_guide(query)` | the guide, the change log, the playbooks, with addresses |
| `market_prices(volume, days)` | what others charge, as quartiles over at least five other shops, never a name |
| `send_feedback(kind, title, detail)` | a wish or a fault, to the maker |
| `check_config(…)` | the shop's own live test |

Everybody gets the same tools and the same rules in the same bytes, so the prefix is shared. What this admin may do is checked when
an operation is called, against the database, at every step; it is not hidden in the prompt.

## Changing things

- **Levels** for each admin, given by the owner: look, change, money, everything.
- **Cards.** A change that asks for confirmation is shown as a card with every value, also the defaults the admin did not mention.
  The press runs the stored request, not a new one the model writes.
- **Once.** Each change has a stored key. `done` is done. `unknown` is never sent again; the admin is told to look.
- **Secrets are typed on the card** by the person, and never pass through the model.
- **After customers' own text was read**, every later change asks first.
- Sign-in, keys and access are never callable by the agent, at any level.

## The loop

- At most 12 model calls and 20 tool calls for one question; then it says what it found.
- When the provider is busy, wait 1.5, 3, 5, then 8 seconds. An early version gave up at once, and owners read «کار نیمه‌تمام بود»
  for every report.
- Old results are dropped from the history first, then old turns, **rarely and in big pieces**: every cut makes the provider forget all
  that follows it. What customers wrote is dropped when a question ends, never between its steps.
- What each step costs, and how to keep it small: [tool-loops.md](tool-loops.md).
- Try a «چطور» question from the guide alone first, one cheap call without tools; the model writes `[[TOOLS]]` when that is not enough.
- The date, the admin's level and the shop's name stand in the second block, the same bytes all day.

## Being trusted

Show what was used (tokens today, yesterday, each question), 👍 and 👎 with a reason, and the page where the same thing can be done by
hand.
