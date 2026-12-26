# What was decided, and what did not work

The event log behind this skill: an AI system for a few hundred Persian shops, built and released between 2026-12-22 and
2026-12-25, with what was added since. Read it before you change a design here; most of the obvious alternatives were tried.

| Day | Decided | Why | Tried first, or ruled out |
| --- | --- | --- | --- |
| 12-22 | One gateway holds every key; shops only name a task | one bill, one place to stop, no key in a shop's files | a key for each shop: owners could not get one |
| 12-22 | The customer's agent has no tools | its input is written by strangers | «read-only» tools for customers |
| 12-22 | The owner decides how far each admin's agent goes; everything may be opened, sign-in and keys never | owners wanted the whole panel, not a demo | a fixed list of safe operations |
| 12-22 | A card shows also what the program fills in by itself | an admin confirmed a change without seeing a default that mattered | showing only what the model sent |
| 12-22 | Notes learned from customers count as customers' text | an instruction could travel through the notes into the owner's agent | trusting them as our own text |
| 12-24 | A kept answer is found by the whole prompt, with only the question loosened | an old fact can never come back | likeness of questions; dropping unknown signs (a planting hole two reviewers found) |
| 12-24 | Shared between shops only when nothing of a shop is in the prompt | one shop must not write another's answers | sharing every general answer |
| 12-25 | A kept answer has no age | the owner: «چرا فقط هفت روز؟ مگر خلافش ثابت شود»; the key already protects | 7 days, and 1 day for the shared ones |
| 12-25 | Prices are signs, filled at sending | every price change threw away all answers | prices inside the text |
| 12-25 | Notes enter the key only by the lines near the question | one learned line threw away all answers | the whole notes in the key |
| 12-25 | The questions every customer asks are answered without a model | a third of the talk is «قیمت، خرید، کانال» | leaving everything to the cache |
| 12-25 | The base information is found from the shop's settings, with a sample to correct | owners do not fill in forms | an empty box «درباره فروشگاه» |
| 12-25 | One subject only; the refusal is a sign, not a hand-over | off-topic talk went to the owner as work | «be helpful» |
| 12-25 | The agent answers tickets by default, until a person takes it | tickets waited for hours at night | only in private chat |
| 12-25 | On by default for new shops, but an update never starts billing a shop that already runs | nobody should find a bill they did not press for | on for everybody at once |
| 12-25 | 👎 asks for one reason, and only then is the text shared | the maker learns, the shop's talk stays its own | collecting every answer |
| 12-26 | Each provider has its own lifetimes in `cost.py` | five minutes was assumed for all; for GPT-6 and DeepSeek the estimate was up to twice too high | one table of lifetimes for everybody |
| 12-26 | A quiet prefix is renewed by a request without an answer | with 20 calls a day an hour's mark alone saved almost nothing | no mark for a quiet shop |
| 12-26 | A command finds the first byte that differs | reading somebody's code misses what a library reorders | reading the code only |

## Things to remember

- «کار نیمه‌تمام بود» in the owner's agent was not the model: the gateway was busy for a second and nobody waited. Look at the
  retry before you blame the answer.
- Corrections must live longer than unused answers (200 days against 180).
- The longest answer and the effort shape an answer too, so they belong in the key.
- Reading a day of logs by the name of each program took fourteen seconds, by their common group a third of a second. Measure
  before you build a watcher on it.

Keep your own log in the shop's `EVENTS.md`:

```bash
python3 scripts/shopagent.py log SHOP "پیشنهاد محصول را کوتاه کردیم" --kind تصمیم \
  --what "حداکثر دو محصول در هر جواب" --why "با ده محصول کسی نمی‌خرید" --ruled-out "فرستادن کل فهرست"
```
