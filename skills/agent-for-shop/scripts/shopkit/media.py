"""Pictures, videos and voices as one question: collect what belongs together, then say in words what it was."""

import threading
from collections import namedtuple

PHOTO, VIDEO, VOICE, SOUND = "[عکس]", "[ویدیو]", "[پیام صوتی]", "[فایل صوتی]"
NOT_OPENED = "(باز نشد)"
MOST_PICTURES, MOST_LONG = 10, 3  # of one question; ``MOST_LONG`` videos and sounds, each may take a minute to open
_KINDS = ((b"\xff\xd8\xff", "image/jpeg"), (b"\x89PNG\r\n\x1a\n", "image/png"), (b"GIF8", "image/gif"))

# One message: its mark ("" for a text), what is written in or under it, its pictures (bytes), what is said in it
Part = namedtuple("Part", "mark words pictures said", defaults=("", (), ""))
Question = namedtuple("Question", "text pictures spoken")


def image_type(data):
    """The media type its first bytes say, or "": a file name and a sender's word are not proof."""
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return next((kind for start, kind in _KINDS if data.startswith(start)), "")


def question(parts):
    """The parts as one question. ``text`` is "" when nothing in them could be read: then say so, and call no model.
    ``spoken`` is true when every word of it was said aloud, so greetings and ready answers still work on it."""
    lines, pictures = [], []
    found = spoken = False
    for part in parts:
        opened = bool(part.pictures or part.said)
        pictures += part.pictures
        found = found or opened or bool(part.words)
        if part.mark in (PHOTO, VIDEO):
            lines.append(" ".join(filter(None, (part.mark, "" if part.pictures else NOT_OPENED, part.words))))
            lines.append(f"صدا: {part.said}" if part.said else "")
        elif part.mark and not part.said:
            lines.append(" ".join(filter(None, (part.mark, NOT_OPENED, part.words))))
        else:
            lines += [part.words, part.said]
    if found:
        spoken = all(p.mark in (VOICE, SOUND) and p.said and not p.words for p in parts)
    return Question("\n".join(filter(None, lines)) if found else "", pictures[:MOST_PICTURES], spoken)


class Gather:
    """What one chat sends within a moment is one question: an album, or a picture and the words after it.

    ``add`` opens a window; ``ready(key, items)`` runs once when it closes, on a timer's thread. The chat goes on
    collecting while its files are opened, until ``more`` finds nothing or ``done`` is called, so a chat never has two such
    jobs. Every way out of the job must reach one of the two."""

    def __init__(self, ready, wait=2.0, most=MOST_PICTURES, timer=threading.Timer):
        self.ready, self.wait, self.most, self.timer = ready, wait, most, timer
        self._lock, self._open = threading.Lock(), {}

    def add(self, key, item):
        if self.join(key, item):
            return
        with self._lock:
            first = key not in self._open
            self._open.setdefault(key, []).append(item)
        if first:
            clock = self.timer(self.wait, self._close, (key,))
            clock.daemon = True
            clock.start()

    def join(self, key, item):
        """Whether the item was added to a question already being collected. Ask first whether a person holds the chat or
        the customer asks for one: such a message must go on, not wait here."""
        with self._lock:
            held = self._open.get(key)
            if held is None:
                return False
            if len(held) < self.most:
                held.append(item)
            return True

    def more(self, key):
        """What came since the last call; when nothing did, the chat is no longer collecting."""
        with self._lock:
            items = self._open.pop(key, [])
            if items:
                self._open[key] = []
            return items

    def done(self, key):
        with self._lock:
            self._open.pop(key, None)

    def _close(self, key):
        try:
            self.ready(key, self.more(key))
        except BaseException:
            self.done(key)
            raise
