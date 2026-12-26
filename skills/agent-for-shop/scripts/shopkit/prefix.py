"""Where two requests stop being the same, read in the order the provider reads them. No call is made.

A cache read ends at the first byte that differs, so that place is the whole answer to «why is it zero?». Works on
the JSON body of Claude's Messages API and of OpenAI's Responses and Chat Completions.
"""

import json
import re
from collections import namedtuple

# mark: the lifetime of a cache mark on this piece, or "" when there is none
Piece = namedtuple("Piece", "path text mark")
Break = namedtuple("Break", "path before after shared total broken kept hint")

_MARKS = ("cache_control", "prompt_cache_breakpoint")
_SETTINGS = ("model", "thinking", "output_config", "reasoning", "reasoning_effort", "speed", "tool_choice", "text",
             "response_format", "verbosity")  # fmt: skip
_HINTS = (
    (r"\b\d{1,2}:\d{2}(?::\d{2})?\b|\b1[6-9]\d{8}(?:\d{3})?\b", "a clock: move it into the message, after the marks"),
    (r"\b(?:19|20|13|14)\d{2}[-/]\d{1,2}[-/]\d{1,2}\b", "a date: one cache a day at best; put it after the marks"),
    (r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-", "a random id: leave it out of the prompt"),
)


def _dump(value):
    # The order of the keys stays as it was sent: another order is another prompt.
    return json.dumps(value, ensure_ascii=False)


def _bare(block):
    return {k: v for k, v in block.items() if k not in _MARKS} if isinstance(block, dict) else block


def _mark(block):
    for name in _MARKS:
        if isinstance(block, dict) and block.get(name):
            return block[name].get("ttl") or "default"
    return ""


def _pieces_of(path, content, head=""):
    if not isinstance(content, list):
        return [Piece(path, head + (content if isinstance(content, str) else _dump(content)), "")]
    out = []
    for i, block in enumerate(content):
        bare = _bare(block)
        plain = isinstance(bare, dict) and set(bare) == {"type", "text"}
        out.append(Piece(f"{path}[{i}]", (head if i == 0 else "") + (bare["text"] if plain else _dump(bare)), _mark(block)))
    return out


def pieces(request):
    """The request as a flat list: tools, then the system text, then the messages."""
    out = [Piece(f"tools[{i}] {t.get('name') or (t.get('function') or {}).get('name', '')}".strip(), _dump(_bare(t)), _mark(t))
           for i, t in enumerate(request.get("tools") or [])]  # fmt: skip
    for name in ("instructions", "system"):
        if request.get(name):
            out += _pieces_of(name, request[name])
    for name in ("input", "messages"):
        turns = request.get(name) or []
        for i, turn in enumerate(turns if isinstance(turns, list) else [{"role": "user", "content": turns}]):
            if "content" not in turn:
                out.append(Piece(f"{name}[{i}]", _dump(_bare(turn)), _mark(turn)))
                continue
            rest = {k: v for k, v in turn.items() if k != "content" and k not in _MARKS}
            out += _pieces_of(f"{name}[{i}].content", turn["content"], _dump(rest) + "\n")
    if _mark(request) and out:  # Claude's automatic mark sits on the last block
        out[-1] = out[-1]._replace(mark=_mark(request))
    return out


def _hint(one, two, path, before, after):
    if path.startswith("tools") and sorted(p.text for p in one) == sorted(p.text for p in two):
        return "the same tools in another order: sort them by name"
    if path.startswith("tools"):
        return "the tools differ: send one fixed list to everybody and refuse at the call"
    try:
        if json.loads(before) == json.loads(after):
            return "the same JSON with its keys in another order: sort the keys"
    except ValueError:
        pass
    if sorted(re.findall(r"\w+", before)) == sorted(re.findall(r"\w+", after)):
        return "the same words in another order: a set, or a query without ORDER BY"
    return ""


def compare(first, second):
    """(settings that differ, Break or None). None: everything the first request sent is the start of the second."""
    settings = [k for k in _SETTINGS if first.get(k) != second.get(k)]
    one, two = pieces(first), pieces(second)
    total, shared = sum(len(p.text) for p in one), 0
    for i, piece in enumerate(one):
        other = two[i] if i < len(two) else Piece("", "", "")
        if (piece.text, piece.path) == (other.text, other.path):
            shared += len(piece.text)
            continue
        at = next((n for n, (a, b) in enumerate(zip(piece.text, other.text)) if a != b), min(len(piece.text), len(other.text)))
        around = slice(max(0, at - 30), at + 50)
        lines = [t.text[t.text.rfind("\n", 0, at) + 1 :].split("\n")[0] for t in (piece, other)]
        tools = [[p for p in ps if p.path.startswith("tools")] for ps in (one, two)]
        hint = _hint(*tools, piece.path, piece.text, other.text) or next(
            (said for pattern, said in _HINTS if [re.findall(pattern, line, re.I) for line in lines][0]
             != re.findall(pattern, lines[1], re.I)), "")  # fmt: skip
        return settings, Break(piece.path, piece.text[around], other.text[around], shared + at, total,
                               [p.path for p in one[i:] if p.mark], [p.path for p in one[:i] if p.mark], hint)  # fmt: skip
    return settings, None


def healthy(first, second):
    """Whether the second request can read all that the first one marked. Without a mark (a provider that caches by
    itself) only the first one's last turn may differ."""
    settings, found = compare(first, second)
    if settings:
        return False
    if not found:
        return True
    marked = found.broken or found.kept
    return not found.broken if marked else found.path.split(".")[0] == pieces(first)[-1].path.split(".")[0]
