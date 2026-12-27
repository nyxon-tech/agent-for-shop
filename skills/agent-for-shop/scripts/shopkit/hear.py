"""A recording as text, with Gemini Transcribe. The key is read from GEMINI_API_KEY and never put in a shop's files.

Any other service fits behind the same two functions; references/media.md compares them."""

import base64
import json
import os
import urllib.request

MODEL = "gemini-transcribe-1"
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"


def request(audio, kind="audio/ogg", words=(), language="fa-IR"):
    """``words`` are the shop's own names, which a machine hears wrong first: products, brands, apps."""
    told = {"languageCodes": [language], "mode": "VERBATIM"}
    if words:
        told["customVocabulary"] = list(words)
    sound = {"inline_data": {"mime_type": kind, "data": base64.b64encode(audio).decode()}}
    return {
        "contents": [{"role": "user", "parts": [sound]}],
        "generationConfig": {"audioTranscriptionConfig": told},
    }


def text_of(answer):
    """The words of an answer; "" for silence."""
    parts = (answer.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
    said = (p.get("text") or (p.get("audioTranscription") or {}).get("text") or "" for p in parts if not p.get("thought"))
    return " ".join(" ".join(said).split())


def hear(audio, kind="audio/ogg", words=(), language="fa-IR", model=MODEL, timeout=60):
    """One call, billed by the minute. The key goes in a header: an address ends up in logs."""
    call = urllib.request.Request(
        URL.format(model),
        json.dumps(request(audio, kind, words, language)).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]},
    )
    with urllib.request.urlopen(call, timeout=timeout) as answer:
        return text_of(json.load(answer))
