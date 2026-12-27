"""A customer's video or sound file taken apart: a few still pictures and its sound in short pieces.

The file comes from a stranger, so it is opened in a process of its own, without this program's settings (its keys are not
there to steal), with little time and memory, and only as one of the containers ``_format`` knows. Nothing is written to
disk. Needs ``pip install "av>=19.1" "pillow>=13"``; nothing else in shopkit does.
"""
from __future__ import annotations

import base64
import io
import json
import os
import subprocess
import sys

FRAMES, SIDE = 6, 1280           # pictures of one video, and their longest side
PIECE, PIECES = 110, 5           # seconds of sound in one piece, and how many are listened to
MAX_FILE = 15_000_000            # Telegram lets a bot download 20 MB; base64 adds a third on the way to a gateway
SECONDS = 45


def take_apart(data: bytes) -> tuple[list[bytes], list[tuple[float, bytes]]]:
    """``(JPEG pictures in order of time, (seconds, Ogg Opus) pieces)``. Raises when it cannot be read."""
    done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__)], input=data, capture_output=True,
                          timeout=SECONDS, env={}, check=False)
    if done.returncode:
        raise ValueError("unreadable")
    found = json.loads(done.stdout)
    return [base64.b64decode(p) for p in found["pictures"]], [(s, base64.b64decode(a)) for s, a in found["sounds"]]


# ─── In the process of its own ────────────────────────────────────────────────

def _format(data: bytes) -> str:
    """The container its first bytes say. A playlist, which could name other files, is none of them."""
    if data[4:8] in (b"ftyp", b"moov", b"wide", b"mdat"):
        return "mov"
    for start, name in ((b"\x1aE\xdf\xa3", "matroska"), (b"OggS", "ogg"), (b"ID3", "mp3"), (b"fLaC", "flac")):
        if data.startswith(start):
            return name
    if data[:4] == b"RIFF" and data[8:12] in (b"WAVE", b"AVI "):
        return "wav" if data[8:12] == b"WAVE" else "avi"
    if data[:1] == b"\xff" and data[1] & 0xe0 == 0xe0:
        return "aac" if data[1] & 0xf6 == 0xf0 else "mp3"
    raise ValueError("container")


def _confine() -> None:
    import resource
    for what, most in ((resource.RLIMIT_CPU, 40), (resource.RLIMIT_FSIZE, 0), (resource.RLIMIT_AS, 3_000_000_000)):
        try:
            resource.setrlimit(what, (most, most))
        except (ValueError, OSError):       # macOS refuses some of them
            pass
    os.nice(10)
    if os.getuid() == 0:
        os.setgroups([])
        os.setgid(65534)
        os.setuid(65534)


def _pictures(av, image_chops, data: bytes) -> list[bytes]:
    with av.open(io.BytesIO(data), format=_format(data)) as box:
        track = next((s for s in box.streams.video if not s.disposition & av.stream.Disposition.attached_pic), None)
        if track is None:
            return []
        length = float(track.duration * track.time_base if track.duration else (box.duration or 0) / av.time_base)
        shots, before = [], None
        for i in range(FRAMES):
            at = max(0.0, length - 0.2) * i / (FRAMES - 1)
            box.seek(int(at * av.time_base))
            shot = None
            for shot in box.decode(track):          # from the key picture before that moment up to it
                if shot.time is None or shot.time >= at:
                    break
            if shot is None:
                continue
            picture = shot.to_image()
            if shot.rotation:
                picture = picture.rotate(shot.rotation, expand=True)
            picture.thumbnail((SIDE, SIDE))
            small = picture.convert("L").resize((64, 64))
            if before is not None and sum(image_chops.difference(small, before).get_flattened_data()) < 64 * 64:
                continue                            # the same screen still
            before, out = small, io.BytesIO()
            picture.save(out, "JPEG", quality=82)
            shots.append(out.getvalue())
        return shots


def _sounds(av, data: bytes) -> list[tuple[float, bytes]]:
    with av.open(io.BytesIO(data), format=_format(data)) as box:
        if not box.streams.audio:
            return []
        even = av.AudioResampler(format="s16", layout="mono", rate=16000, frame_size=320)
        pieces, frames = [], []

        def close() -> None:
            out = io.BytesIO()
            with av.open(out, "w", format="ogg") as made:
                voice = made.add_stream("libopus", rate=16000, layout="mono", bit_rate=24000)
                for n, frame in enumerate(frames):
                    frame.pts = n * 320
                    made.mux(voice.encode(frame))
                made.mux(voice.encode(None))
            pieces.append((len(frames) / 50, out.getvalue()))
            frames.clear()

        for sound in box.decode(box.streams.audio[0]):
            for frame in even.resample(sound):
                frames.append(frame)
                if len(frames) == PIECE * 50:
                    close()
                    if len(pieces) == PIECES:
                        return pieces
        if len(frames) > 25:                        # less than half a second says nothing
            close()
        return pieces


def _main() -> None:
    import av
    from PIL import Image, ImageChops
    Image.preinit()
    data = sys.stdin.buffer.read(MAX_FILE + 1)
    _confine()
    found = {"pictures": _pictures(av, ImageChops, data), "sounds": _sounds(av, data)}
    json.dump({"pictures": [base64.b64encode(p).decode() for p in found["pictures"]],
               "sounds": [(s, base64.b64encode(a).decode()) for s, a in found["sounds"]]}, sys.stdout)


if __name__ == "__main__":
    _main()
