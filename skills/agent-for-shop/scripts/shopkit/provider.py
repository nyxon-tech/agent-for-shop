"""The same messages as a request of Claude's Messages API, and its usage in the words of the ledger."""

HOUR = 3600
MOST_MARKS = 4  # Claude takes four breakpoints in one request


def claude_request(messages, model="claude-haiku-5-5", effort="low", max_tokens=2100, lifetimes=None):
    """The arguments of ``client.messages.create``. Thinking counts as output, so ``max_tokens`` leaves room for it."""
    marks = sorted(lifetimes or {i: 300 for i, m in enumerate(messages) if "cache" in m})[-MOST_MARKS:]
    system, turns = [], []
    for index, m in enumerate(messages):
        block = {"type": "text", "text": m["content"]}
        if index in marks:
            hour = (lifetimes or {}).get(index) == HOUR
            block["cache_control"] = {"type": "ephemeral", "ttl": "1h"} if hour else {"type": "ephemeral"}
        if m["role"] == "system":
            system.append(block)
        elif turns and turns[-1]["role"] == m["role"]:
            turns[-1]["content"].append(block)
        else:
            turns.append({"role": m["role"], "content": [block]})
    return {
        "model": model,
        "max_tokens": max_tokens,
        "output_config": {"effort": effort},
        "system": system,
        "messages": turns,
    }


def claude_usage(usage):
    """``usage`` of a response, as a plain dict. ``input_tokens`` there is only what the cache did not cover."""
    write = usage.get("cache_creation_input_tokens") or 0
    hour = min(write, (usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0)
    return {
        "input": usage.get("input_tokens") or 0,
        "cached": usage.get("cache_read_input_tokens") or 0,
        "write": write - hour,
        "write_hour": hour,
        "output": usage.get("output_tokens") or 0,
    }


def ask_claude(request):
    """(text, whether it is a whole answer, usage). Needs ``pip install anthropic`` and a sign-in or a key in the
    environment; the key never goes into a shop's files."""
    import anthropic

    answer = anthropic.Anthropic(timeout=60, max_retries=1).messages.create(**request)
    said = "".join(b.text for b in answer.content if b.type == "text").strip()
    return said, answer.stop_reason == "end_turn" and bool(said), claude_usage(answer.usage.model_dump())
