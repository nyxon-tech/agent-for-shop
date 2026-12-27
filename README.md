<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="agent for shop. Teach an AI agent one shop; keep its answers true and its bill small. A till receipt of four questions: hi there, answered by code, free; what are your hours, ready answer, free; how can I pay, kept answer, free; delivery to Shiraz, the model, $0.00019.">
</p>

<p align="center"><b>English</b> · <a href="./README.fa.md">فارسی</a></p>

**A complete skill for building an AI agent that serves one shop.** It takes the shop's own facts as Markdown files, trains the agent from the owner's words, answers in Persian first, understands the pictures, videos and voices customers send, hands over to a person when it should, and pays the model only for what nobody has asked before.

It holds what NYXON learned while building such a system for a few hundred shops: the prompts, the code, the tests, and a log of what was decided and what did not work.

<a name="why"></a>
<h2><img src="./assets/readme/head-why.svg" width="100%" alt="Why it costs so little"></h2>

Most questions never reach the model. A greeting is answered by code, a fixed question by an answer the shop wrote, a repeated one by the answer kept from the last time. Prices inside a kept answer are filled in at the moment of sending, so they are never old.

What does reach the model begins with the same text every time, and the provider reads that part back at a tenth of its price or less:

<p align="center">
  <img src="./assets/readme/prompt-order.svg" width="100%" alt="Three calls drawn to scale. First question: rules, shop, notes and question are all paid. Next question: everything but the question is read back. With a clock at the top nothing matches and all of it is paid again.">
</p>

One moving byte near the top, such as the time or the customer's name, and every call pays full price. The skill puts things in the right order, chooses how long the cache should live from the shop's traffic, and proves that the shared part does not move. When a program you already have reads nothing from the cache, `shopagent.py prefix` compares two of its requests and shows the first byte that differs.

What a month may cost, for 300 questions a day that reach this point (3,300 tokens in, 250 out):

| Model | No cache | With cache | With kept answers too |
| --- | ---: | ---: | ---: |
| Claude Haiku 5.5 | $4.09 | $1.67 | $1.17 |
| Claude Sonnet 5.6 | $81.90 | $30.60 | $21.43 |
| Claude Opus 5.6 | $163.80 | $61.20 | $42.86 |

These are estimates by `shopagent.py cost` from prices read on 25 December 2026, with 30% of the questions already answered before. Thinking tokens are billed as output and come on top.

<a name="install"></a>
<h2><img src="./assets/readme/head-install.svg" width="100%" alt="Install"></h2>

**Claude Code**, as a plugin:

```text
/plugin marketplace add nyxon-tech/agent-for-shop
/plugin install agent-for-shop@agent-for-shop
```

**By hand**, for any agent that reads Agent Skills: copy `skills/agent-for-shop` into its skills folder, for example `~/.claude/skills/agent-for-shop`, and start a new session.

The scripts need Python 3.10 or newer and nothing else. A real answer from the model also needs `pip install anthropic` and your own Claude credential in the environment. Opening videos and voices needs `pip install av pillow`, and hearing them a `GEMINI_API_KEY`.

<a name="first-shop"></a>
<h2><img src="./assets/readme/head-first-shop.svg" width="100%" alt="Your first shop"></h2>

Say it in your own words:

> I have a leather shop called Charm Azar. Make me a support agent that answers my customers. Our site is …, the wallet costs …

The agent makes the shop's folder, fills in what you said, and asks only for what is missing. By hand it is the same few commands:

```bash
cd skills/agent-for-shop/scripts
python3 shopagent.py new   ~/my-shop
python3 shopagent.py check ~/my-shop
python3 shopagent.py show  ~/my-shop "روش پرداخت چیه؟"
python3 shopagent.py test  ~/my-shop
python3 shopagent.py test  ~/my-shop --live
```

In order: make the shop's files, see what is missing or secret, read exactly what the model would read, test which layer answers each question (free), and test the real answers (billed).

To see it work before you fill in anything, use the invented coffee shop in `assets/example-shop`.

<a name="files"></a>
<h2><img src="./assets/readme/head-files.svg" width="100%" alt="What the agent knows"></h2>

Everything about a shop is in Markdown that its owner can read and correct:

| File | What it holds |
| --- | --- |
| `SHOP.md` | the base information: name, links, hours, payment, delivery, buying steps, refunds, tone |
| `PRODUCTS.md` | products and today's prices; or read them from the shop's database |
| `TRAINING.md` | what you would tell a new colleague on the first day |
| `NOTES.md` | tone and answers learned from the owner's own replies |
| `NOTICES.md` | today's news, each with its last day |
| `READY.md` | fixed answers that need no model |
| `articles/` | one subject per file, given only when a question touches it |
| `QUESTIONS.md` | the test questions |
| `EVENTS.md` | the event log: what was decided, changed or broke, why, and what did not help |

A line that still holds `[…]` is never told to a customer, so a half-filled folder is safe.

<a name="inside"></a>
<h2><img src="./assets/readme/head-inside.svg" width="100%" alt="What is inside"></h2>

| Path | What |
| --- | --- |
| [`SKILL.md`](./skills/agent-for-shop/SKILL.md) | the seven steps and the rules that hold everywhere |
| [`caching.md`](./skills/agent-for-shop/references/caching.md) | both caches, live prices, Claude, OpenAI and others in numbers, and how to repair a program that reads nothing |
| [`tool-loops.md`](./skills/agent-for-shop/references/tool-loops.md) | an agent with tools that burns tokens, and how to make it cheap |
| [`shop-facts.md`](./skills/agent-for-shop/references/shop-facts.md) · [`learning.md`](./skills/agent-for-shop/references/learning.md) | collecting the facts, training from replies |
| [`prompt.md`](./skills/agent-for-shop/references/prompt.md) | the sixteen rules and why each is there |
| [`handover.md`](./skills/agent-for-shop/references/handover.md) · [`safety.md`](./skills/agent-for-shop/references/safety.md) | when a person takes over; privacy and money |
| [`media.md`](./skills/agent-for-shop/references/media.md) | pictures, videos and voices from customers, and which service hears Persian |
| [`models-and-cost.md`](./skills/agent-for-shop/references/models-and-cost.md) | models, prices, one gateway for many shops |
| [`admin-agent.md`](./skills/agent-for-shop/references/admin-agent.md) | the owner's assistant, with tools and permissions |
| [`architecture.md`](./skills/agent-for-shop/references/architecture.md) · [`testing.md`](./skills/agent-for-shop/references/testing.md) | connecting it, testing it |
| [`decisions.md`](./skills/agent-for-shop/references/decisions.md) | what was decided, and what was tried and dropped |
| [`scripts/shopkit`](./skills/agent-for-shop/scripts/shopkit) | the working parts, to use or to port |

<a name="checked"></a>
<h2><img src="./assets/readme/head-checked.svg" width="100%" alt="What was tested"></h2>

- 62 tests pass on Python 3.11, 3.12 and 3.13. Run them from `skills/agent-for-shop/scripts`:

  ```bash
  python3 -m unittest discover -s tests
  ```

- The request to Claude was checked against the official `anthropic` SDK with a stand-in server; the request to OpenAI only against the types of the official `openai` SDK (3.76.1).
- Two trial tasks were given to a fresh agent that had only this skill: a new shop from one message, and a bot whose cache was never read. What it stumbled over was then repaired.
- **Not tested yet:** a real, paid answer from a model, or a real voice, through this copy of the code. The same design heard real Persian voices in a running support desk. Run `test --live` on your own questions before customers see it.

## License

[MIT](./LICENSE) © 2026 NYXON: use it, change it, share it, also in paid work; keep the copyright notice. The NYXON name and logo are not part of the license. Images are drawn by [`tools/readme_art.py`](./tools/readme_art.py) in Vazirmatn (SIL Open Font License 1.1).

<p align="center">
  <a href="https://nyxon.tech"><img src="./assets/readme/powered-by-nyxon.svg" width="250" alt="Powered by NYXON"></a>
</p>
