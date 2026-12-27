"""The same messages as a request of Claude's Messages API or OpenAI's Responses API, and the usage of both in the words
of the ledger."""

import base64

from .media import image_type

HOUR, HALF_DAY = 3600, 43_200
MOST_MARKS = 4  # both take four breakpoints in one request


def _pictures(m):
    return [(image_type(p) or "image/jpeg", base64.b64encode(p).decode()) for p in m.get("pictures", ())]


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
            continue
        seen = [
            {"type": "image", "source": {"type": "base64", "media_type": kind, "data": data}} for kind, data in _pictures(m)
        ]  # before the words about them
        if turns and turns[-1]["role"] == m["role"]:
            turns[-1]["content"] += [*seen, block]
        else:
            turns.append({"role": m["role"], "content": [*seen, block]})
    return {
        "model": model,
        "max_tokens": max_tokens,
        "output_config": {"effort": effort},
        "system": system,
        "messages": turns,
    }


def claude_renewal(request):
    """The same prefix with no answer: writes it, or starts its lifetime again for the price of a read. Everything that
    shapes the prefix (model, effort, system) stays; only the marks of the system text are kept."""
    return {**request, "max_tokens": 0, "messages": [{"role": "user", "content": "renew"}]}


def openai_request(messages, model="gpt-6-luna", effort="low", max_tokens=2100, lifetimes=None):
    """The arguments of ``client.responses.create``. The rules are a developer message and not ``instructions``: a mark
    cannot stand there. Mode «explicit» writes only what is marked, never the customer's question."""
    marks = sorted(lifetimes if lifetimes is not None else {i for i, m in enumerate(messages) if "cache" in m})[-MOST_MARKS:]
    turns = []
    for index, m in enumerate(messages):
        if m["role"] == "assistant":  # an earlier answer goes back as plain text, and cannot be marked
            turns.append({"role": "assistant", "content": m["content"]})
            continue
        block = {"type": "input_text", "text": m["content"]}
        if index in marks:
            long = (lifetimes or {}).get(index) == HALF_DAY
            block["prompt_cache_breakpoint"] = {"mode": "explicit", "ttl": "12h" if long else "30m"}
        seen = [{"type": "input_image", "image_url": f"data:{kind};base64,{data}"} for kind, data in _pictures(m)]
        turns.append({"role": "developer" if m["role"] == "system" else m["role"], "content": [*seen, block]})
    return {
        "model": model,
        "max_output_tokens": max_tokens,
        "reasoning": {"effort": effort},
        "prompt_cache_options": {"mode": "explicit"},
        "store": False,
        "input": turns,
    }


def openai_usage(usage):
    """``input_tokens`` there is the whole prompt, so what was read and written is taken out of it."""
    details = usage.get("input_tokens_details") or {}
    cached, write = details.get("cached_tokens") or 0, details.get("cache_write_tokens") or 0
    long = min(write, (details.get("cache_write_tokens_details") or {}).get("ttl_12h_tokens") or 0)
    return {
        "input": max(0, (usage.get("input_tokens") or 0) - cached - write),
        "cached": cached,
        "write": write - long,
        "write_hour": long,
        "output": usage.get("output_tokens") or 0,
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
