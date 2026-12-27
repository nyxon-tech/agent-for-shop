# Changelog

## 1.2.1 - 2026-12-27

- `media.md` and both READMEs say what real Persian voices showed: they were understood, how long it took, and what is still untested.

## 1.2.0 - 2026-12-27

- Customers' pictures, videos and voices: `references/media.md`, from collecting an album into one question to what each file costs.
- New parts to port: `media` (many messages into one question), `clip` (a video as a few moments and its sound, opened in a process of its
  own) and `hear` (Persian voice into text with Gemini Transcribe). Both request builders carry pictures.
- `shopagent.py open FILE` shows what the model would get of a file, and `ask --file` puts one beside a question.
- A comparison of five services that turn speech into text, with prices, dates and sources, and why a free tier is not for customers.
- Learning from the owner's voice answers; safety rules for pictures, receipts and files from strangers.

## 1.1.0 - 2026-12-26

- `shopagent.py prefix one.json two.json`: finds the first byte where two requests differ, names the usual cause and says which cache
  marks are lost. For Claude and OpenAI, without a call.
- A new guide for agents with tools, whose own steps are most of the bill: `references/tool-loops.md`.
- Caching on OpenAI (GPT-5.6 and later), DeepSeek, Gemini and OpenRouter in numbers, and a request builder for OpenAI's Responses API.
- Corrected: `cost` assumed a five-minute lifetime for every provider. OpenAI's 30 minutes and 12 hours and DeepSeek's hours are now used,
  and their estimates with a cache are lower. Claude's numbers did not change.
- Keeping a quiet prefix warm on Claude for the price of a read, with a «+ warm» column in `cost`.
- `usage` shows the share of the input read from the cache and says when something is wrong.

## 1.0.1 - 2026-12-25

- The repository is public, under the MIT license.
- The marketplace is named `agent-for-shop`, so it can sit beside NYXON's other skills instead of replacing them.

## 1.0.0 - 2026-12-25

- The `agent-for-shop` skill: seven steps from an empty folder to an agent that answers customers.
- Two caches: the provider's prompt cache with a lifetime chosen from the traffic, and kept answers keyed by the whole prompt.
- Live prices, ready answers, learning from the owner's own replies, handover, safety, cost, and an owner's assistant with tools.
- Persian prompts, an empty and a filled-in shop, an event log, and a command line with no dependencies.
