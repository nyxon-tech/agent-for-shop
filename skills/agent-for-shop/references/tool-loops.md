# An agent with tools that burns tokens

For the owner's agent, a panel's assistant, or any agent that calls tools in steps. Read [caching.md](caching.md) first; this is what a
loop adds to it.

## Why it costs so much

Every step sends everything again: tools, rules, the talk, and every result so far. Ten steps with a prefix of 30,000 tokens are 300,000
tokens of input for one question, before the results are counted. The answer the person reads is a few hundred.

So look at three numbers for one ordinary question, from the usage of each step: how large the **prefix** is, how many **steps** it took,
and how much each **result** added. Work on the largest. Do not begin with the model.

## 1. The tools come first in the prompt

They stand before the rules. One tool more, less or moved, and nothing after it can be read.

- **The same list for everybody**, sorted, in the same bytes. What this person may do is checked when a tool is called. If the model
  should know the limits beforehand, say so in a block *after* the shared mark.
- **Not one tool for each operation.** Above about ten, choose:

| | How | Good when |
| --- | --- | --- |
| Three general tools | `find_operations`, `describe_operation`, `call_operation` ([admin-agent.md](admin-agent.md)) | hundreds of operations, any provider |
| The provider's tool search | `defer_loading: true` on the rare tools, and its search tool beside them | Claude or OpenAI; the definitions pass 10,000 tokens |
| Only the few that are used daily, whole | the rest through one of the two above | most questions need the same three to five |

  Claude's documentation gives 85% less text for definitions with tool search, and says that choosing the right tool gets worse above 30 to
  50 tools. Found tools are added at the end, so the prefix stays. At least one tool must not be deferred, and a deferred one takes no mark.
  Looking a tool up costs a step: count the whole question before and after, not only the prefix.
- **To switch tools off for a while** leave the list alone. OpenAI: `tool_choice` with `allowed_tools`, or `none`. Claude: refuse at the
  call, with a sentence the model can act on.

## 2. Two marks, two lifetimes

```
tools, rules            the same for everybody      long lifetime    mark
this person, today      the same for this talk
the talk and the steps  grows with every step       short lifetime   mark on the last block
```

On Claude the second is the automatic one (`cache_control` at the top of the request). The steps follow each other in seconds, so
5 minutes is enough there; a person who thinks for ten minutes needs the hour on the first. The longer must stand before the shorter.
A healthy loop **reads** all that was before and **writes** only the last step. If each step writes the whole talk, something in it moves.

On Claude a step that adds more than 20 blocks can miss the last mark; calls made together count as one.

## 3. The talk only grows at its end

| Instead of | Do |
| --- | --- |
| changing the rules or the date in the middle | add a message: on Claude's newest models (not Sonnet 5) one with the role `system`, on OpenAI `developer` |
| dropping the oldest turn each time | cut seldom and much: for instance half of it when 100,000 tokens are reached |
| shortening each old result as soon as it is used | return it short in the first place |
| another model for an easy step | a separate small call with its own short prompt, that hands back one line |
| another effort for a hard question | choose it when the talk starts. In the middle: OpenAI's `configuration_update`; on Claude a `system` message that holds only the effort (beta) |
| a summary written by a call with other rules | the same tools, rules and talk, with «summarise» as the last message: then the whole talk is read, not paid |

Send the model's own turns back exactly as they came, thinking blocks too. Claude's newest models refuse or drop thinking whose history was
edited.

Clearing old results at the provider (context editing) makes room; it does not save. In Anthropic's own measurement it cost more than it
saved, because every clearing writes the rest again. A summary paid off only in long talks.

## 4. Small results, few steps

A result is paid for once as new input and then read again by **every** later step.

- Return the fields that answer the question, not the row as it is stored. Ten rows and the total, with a way to ask for more.
- Cut by the size the model needs (a few thousand characters), not by what the program allows. Say in the cut what to narrow.
- Let one tool do what always goes together: «the customer and the last five invoices», not three calls.
- Sums, counts and comparisons are done by the database. A model that adds up 200 rows is slow, dear and sometimes wrong.
- A long text goes to a file or a table; the talk holds its address and one line.
- Failed calls stay in the talk, in one line: without them the model tries the same again.
- An end to every question: at most 12 calls of the model, 20 of tools.

## 5. What needs no model

Before the loop, as for customers: a report the owner asks for each morning is a button or a scheduled message. A «چطور» question is
first tried from the guide with one cheap call and no tools.

## Prove it

1. Keep the usage of every step: `input`, `cache read`, `cache write`, `output`, and the number of the step.
2. Write the bodies of three steps of one question, and of the first step of two people, to files:
   `shopagent.py prefix step1.json step2.json step3.json`, then `shopagent.py prefix ali.json sara.json`. Both must say ok.
3. Take ten ordinary questions. Compare the cost **of a whole question** and whether it was answered right, before and after. One change at
   a time: a smaller prefix that needs two more steps is not a saving.
4. In a warm loop most of the input should be read from the cache. OpenAI's customers reported 85 to 91% after such work; take it as a
   direction, not as a promise.

## Where this comes from

Read on 2026-12-26; check before you rely on a number.

- Claude: [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching),
  [cache diagnostics](https://platform.claude.com/docs/en/build-with-claude/cache-diagnostics),
  [tool search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool),
  [context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing),
  [how Claude Code does it](https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/)
- OpenAI: [prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching),
  [GPT-6 and its cache](https://openai.com/index/better-prompt-caching-for-gpt-6/)
- [DeepSeek](https://api-docs.deepseek.com/guides/kv_cache), [Gemini](https://ai.google.dev/gemini-api/docs/caching),
  [OpenRouter](https://openrouter.ai/docs/guides/best-practices/prompt-caching)
- [Manus on the cache of an agent](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)
- Likeness of questions: [OpenRouter's test](https://openrouter.ai/blog/tutorials/semantic-caching/),
  [arXiv 2611.40702](https://arxiv.org/pdf/2611.40702)
