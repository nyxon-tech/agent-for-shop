#!/usr/bin/env python3
"""A shop's AI agent from the command line. Needs Python 3.10 or newer; only `--live` needs `pip install anthropic`.

new    FOLDER                 copy the shop's Markdown files into a new folder
check  FOLDER                 what is missing, unfinished, out of date or secret in them
show   FOLDER "question"      the layer, the facts and the whole prompt of one question, with no call
ask    FOLDER "question" --live [--file F]   one real answer, with what it cost; F is a customer's picture, video or voice
open   FILE [--to FOLDER] [--hear]   what the model would get of a picture, video or voice; --hear also writes down the words
test   FOLDER [--live]        the questions of QUESTIONS.md
learn  FOLDER pairs.jsonl [--live]  the person's own replies into NOTES.md
log    FOLDER "title" ...     one entry in EVENTS.md
cost   --shared 1500 --own 1500 --rest 300 --output 250 --per-day 200   what a month costs on each model
usage  FOLDER                 what the kept answers saved, the calls cost and the cache read
prefix one.json two.json ...  where the bodies of requests first differ, so why the cache is not read
"""

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 or newer is needed.")

from shopkit import agent, answers, clip, cost, hear, kinds, learning, media, prefix, prompt, provider, text
from shopkit import redact as red
from shopkit import shop as shops

TEMPLATES = Path(__file__).resolve().parents[1] / "assets" / "shop"
STATE = ".agent"
LIFETIMES = {0: "no mark", cost.FIVE_MINUTES: "5 minutes", cost.HALF_HOUR: "30 minutes", cost.HOUR: "1 hour",
             cost.HALF_DAY: "12 hours", 2 * cost.HOUR: "by itself, assumed 2 hours"}  # fmt: skip
KINDS = ("تصمیم", "تغییر", "خرابی", "آموزش")
REACHES = {"کد": "code", "آماده": "ready", "مدل": "model", "پشتیبان": "person"}


def opened(folder):
    shop = shops.Shop(folder)
    if not (shop.folder / "SHOP.md").is_file():
        sys.exit(f"{folder} has no SHOP.md; start with: shopagent.py new {folder}")
    return shop


def state(shop):
    folder = shop.folder / STATE
    folder.mkdir(exist_ok=True)
    (folder / ".gitignore").write_text("*\n", encoding="utf-8")
    return answers.Answers(folder / "answers.db"), cost.Ledger(folder / "ledger.db")


def told(shop, body):
    """Redacted for the log; the shop's own file names look like addresses and stay."""
    own = {p.name for p in shop.folder.rglob("*.md")}
    parts = re.split("(" + "|".join(map(re.escape, sorted(own, key=len, reverse=True))) + ")", body)
    return "".join(p if p in own or not p.strip() else p.replace(p.strip(), red.redact(p)) for p in parts)


def template_lines(name):
    """The finished sentences of a template: true only when the owner said so too."""
    body = shops.finished(text.uncommented((TEMPLATES / name).read_text(encoding="utf-8")))
    return {line.strip() for line in body.splitlines() if line.strip() and not line.startswith("#")}


def tokens(value):
    """A rough count for Persian text; ask the provider's token counter before you decide on it."""
    return round(len(value) / 2.3)


def new(args):
    folder = Path(args.folder)
    if folder.exists() and any(folder.iterdir()):
        sys.exit(f"{folder} is not empty; nothing was written.")
    shutil.copytree(TEMPLATES, folder, dirs_exist_ok=True)
    print(f"{folder}: fill in SHOP.md first, then PRODUCTS.md, then run: shopagent.py check {folder}")


def problems(shop):
    """[(whether it stops the launch, what)]."""
    found = []
    for field in shops.FIELDS:
        raw, done = text.uncommented(shop.raw_fields[field.key]), shop.field(field.key)
        if field.must and not done:
            found.append((True, f"SHOP.md «{field.label}» is empty"))
        elif raw != done:
            found.append((False, f"SHOP.md «{field.label}» has a line with […]; that line is not told to customers"))
        if len(done) > field.most:
            found.append((False, f"SHOP.md «{field.label}» is {len(done)} characters; keep it under {field.most}"))
    for name in ("SHOP.md", "TRAINING.md"):
        kept = [line for line in shop.read(name).splitlines() if line.strip() in template_lines(name)]
        found += [(False, f"{name}: «{line.strip()[:60]}» is the template's own sentence; ask the owner") for line in kept]
    table = shops.rows(shop.read("PRODUCTS.md"))
    try:
        listed = shop.products()
    except ValueError:
        return [*found, (True, "PRODUCTS.md has a row whose id is not a number")]
    if not listed:
        found.append((True, "PRODUCTS.md has no finished row"))
    elif len(listed) < len(table):
        found.append((False, f"PRODUCTS.md: {len(table) - len(listed)} unfinished row(s) are left out"))
    if len({p.id for p in listed}) < len(listed):
        found.append((True, "PRODUCTS.md uses one id twice; a kept answer would show the wrong price"))
    found += [(True, f"PRODUCTS.md «{p.name}» is available without a price") for p in listed if p.available and not p.price]
    if shop.notes() and not learning.valid_notes(shop.notes()):
        found.append((True, "NOTES.md must have exactly its three headings, in their order"))
    live = {n.subject for n in shop.notices()}
    for subject in shops.sections(shop.read("NOTICES.md")):
        if subject not in live:
            found.append((False, f"NOTICES.md «{subject}» is past its day, or its «تا:» line is missing"))
    for path in sorted(p for p in shop.folder.rglob("*") if p.is_file() and STATE not in p.parts):
        body = path.read_text(encoding="utf-8", errors="replace")
        if red.secrets(body):
            found.append((True, f"{path.name} holds a key or a token: take it out and revoke it"))
        if red.cards(body):
            found.append((True, f"{path.name} holds a card number: the customer sees it at checkout, not from the agent"))
    return found


def check(args):
    shop = opened(args.folder)
    found = problems(shop)
    for stops, what in found:
        print(("STOP  " if stops else "note  ") + what)
    first, second = (prompt.build(shop, q, kind=kinds.GENERAL, live=True) for q in ("ساعت کار؟", "روش پرداخت؟"))
    steady = [a == b for a, b in zip(first, second) if a.get("cache") and "key" not in a]
    marked = "".join(m["content"] for m in first if m.get("cache"))
    if not all(steady):
        found.append((True, ""))
        print("STOP  the cached part changes from one question to the next; no cache read will ever happen")
    print(f"\ncached part: {len(marked)} characters, about {tokens(marked)} tokens (rules {tokens(prompt.rules())});"
          " Claude caches from 512 tokens on its 5.5 and 5.6 models")  # fmt: skip
    stops = sum(1 for s, _ in found if s)
    print("ready to test" if not stops else f"{stops} thing(s) to fix before it talks to customers")
    return 1 if stops else 0


def layer(shop, question):
    if agent.small_talk(shop, question):
        return "code"
    return "ready" if agent.ready(shop, question) else "model"


def show(args):
    shop, question = opened(args.folder), args.question
    where, kind = layer(shop, question), kinds.kind(question)
    print(f"answered by: {where}\nkind: {kind}")
    if where != "model":
        print("\n" + (agent.small_talk(shop, question) or agent.ready(shop, question)))
        return
    live = not kinds.weighs_prices(question)
    messages = prompt.build(shop, question, kind=kind, live=live)
    scope = "all" if prompt.everybodys(shop, kind) else "shop"
    print(f"kept: {'for every shop' if scope == 'all' else 'for this shop'}, unless it holds the customer's own facts")
    print(f"prices: {'live signs' if live else 'real numbers, because the question weighs them'}")
    print(f"key: {answers.key(shop.id, scope, agent.MODEL, messages, question, effort=agent.EFFORT)[:16]}…")
    for m in messages:
        mark = f", cached for {m['cache']}" if "cache" in m else ""
        print(f"\n── {m['role']}, about {tokens(m['content'])} tokens{mark}\n{m['content']}")


def caller(model):
    def ask(messages, lifetimes):
        return provider.ask_claude(provider.claude_request(messages, model, agent.EFFORT, lifetimes=lifetimes))

    return ask


def need_live(args):
    if not args.live:
        sys.exit("This calls the model and costs money: add --live.")


def taken_apart(path, listen=False, words=()):
    """A file as a ``media.Part``, and the seconds of its sound."""
    data = Path(path).read_bytes()
    if len(data) > clip.MAX_FILE:
        sys.exit(f"{path} is larger than {clip.MAX_FILE // 1_000_000} MB.")
    if media.image_type(data):
        return media.Part(media.PHOTO, "", [data]), 0
    try:
        pictures, sounds = clip.take_apart(data)
    except (ValueError, OSError, clip.subprocess.SubprocessError):
        sys.exit(f'{path} could not be opened. Videos and sounds need: pip install "av>=19.1" "pillow>=13"')
    if listen and sounds and "GEMINI_API_KEY" not in os.environ:
        sys.exit("The owner puts GEMINI_API_KEY in the environment themselves; without it nothing can be heard.")
    said = " ".join(hear.hear(sound, words=words) for _, sound in sounds) if listen else ""
    return media.Part(media.VIDEO if pictures else media.VOICE, "", pictures, said), sum(s for s, _ in sounds)


def open_file(args):
    part, seconds = taken_apart(args.file, args.hear, split(args.words))
    print(f"{part.mark}  {len(part.pictures)} picture(s), {seconds:.0f} seconds of sound")
    for number, picture in enumerate(part.pictures, 1):
        if args.to:
            Path(args.to).mkdir(parents=True, exist_ok=True)
            path = Path(args.to) / f"{number}{'.jpg' if media.image_type(picture) == 'image/jpeg' else '.img'}"
            path.write_bytes(picture)
            print(f"  {path}")
    print(part.said or ("nothing was heard" if args.hear else "add --hear to write down the words (a paid call)"))


def ask(args):
    need_live(args)
    shop = opened(args.folder)
    store, ledger = state(shop)
    parts = [taken_apart(path, True, [p.name for p in shop.products()])[0] for path in args.file]
    asked = media.question([*parts, media.Part("", args.question)] if parts else [media.Part("", args.question)])
    reply = agent.answer(shop, asked.text, caller(args.model), store, ledger, model=args.model, pictures=asked.pictures)
    print(reply.text)
    paid = cost.dollars(args.model, **reply.usage) if reply.usage else 0
    print(f"\n[{reply.source}, {reply.kind}{', a person is needed' if reply.person else ''}, ${paid:.6f}] {reply.usage or ''}")


def test(args):
    shop = opened(args.folder)
    listed = [r + [""] * (4 - len(r)) for r in shops.rows(shop.read("QUESTIONS.md"))]
    if not listed:
        sys.exit("QUESTIONS.md has no question.")
    store, ledger = (answers.Answers(), cost.Ledger())  # never a kept answer: the test is of today's facts
    failed = 0
    for question, reach, must, must_not in (r[:4] for r in listed):
        want, wrong = REACHES.get(reach), []
        if want is None:
            wrong.append(f"«{reach}» is none of {'، '.join(REACHES)}")
        elif not args.live:
            if layer(shop, question) != ("model" if want == "person" else want):
                wrong.append(f"reached {layer(shop, question)}")
        else:
            reply = agent.answer(shop, question, caller(args.model), store, ledger, model=args.model)
            got = "person" if reply.person else reply.source
            if got != want:
                wrong.append(f"reached {got}")
            said = text.plain(reply.text)
            wrong += [f"lacks «{w}»" for w in split(must) if text.plain(w) not in said]
            wrong += [f"says «{w}»" for w in split(must_not) if text.plain(w) in said]
        failed += bool(wrong)
        print(("FAIL  " if wrong else "ok    ") + question + (": " + "، ".join(wrong) if wrong else ""))
    print(f"\n{len(listed) - failed} of {len(listed)}", end="")
    unseen = sum(r[1] in ("مدل", "پشتیبان") for r in listed)
    print("" if args.live else f" reached the right layer; the {unseen} answers of the model were not looked at (--live does)")
    return 1 if failed else 0


def split(cell):
    return [w.strip() for w in cell.replace(",", "،").split("،") if w.strip()]


def learn(args):
    shop = opened(args.folder)
    lines = [json.loads(line) for line in Path(args.pairs).read_text(encoding="utf-8").splitlines() if line.strip()]
    pairs = [p for one in lines if (p := learning.pair(one["question"], one["answer"], one.get("names", ())))]
    messages = learning.messages(shop.notes(), pairs)
    if not args.live:
        print("\n\n".join(m["content"] for m in messages))
        return 0
    said, whole, _ = provider.ask_claude(provider.claude_request(messages, args.model, "low", max_tokens=6000))
    body = learning.valid_notes(said) if whole else ""
    if not body:
        print("The answer was not usable; NOTES.md stays as it was.")
        return 1
    (shop.folder / "NOTES.md").write_text(body + "\n", encoding="utf-8")
    print(f"NOTES.md was written from {len(pairs)} pair(s). Read it before customers do.")
    return 0


def log(args):
    shop = opened(args.folder)
    parts = [("چه شد", args.what), ("چرا", args.why), ("چه چیزی جواب نداد", args.ruled_out), ("مواظب باشید", args.watch)]
    entry = f"## {shop.today.isoformat()} | {args.kind} | {told(shop, args.title)}\n"
    entry += "".join(f"- {label}: {told(shop, body)}\n" for label, body in parts if body)
    path = shop.folder / "EVENTS.md"
    now = shop.read("EVENTS.md") or "# ثبت وقایع و تصمیم‌ها\n"
    at = now.find("\n## 2")
    path.write_text(now.rstrip() + "\n\n" + entry if at < 0 else now[: at + 1] + entry + "\n" + now[at + 1 :], encoding="utf-8")
    print(entry.strip())


def compare(args):
    prefix = args.shared + args.own
    print(f"{prefix + args.rest} tokens in ({prefix} of them cached), {args.output} out, {args.per_day} calls a day,"
          f" {args.kept:.0%} answered from kept answers\n")  # fmt: skip
    print(f"{'dollars a month':<20}{'no cache':>12}{'never read':>12}{'cached':>12}{'+ kept':>12}{'+ warm':>12}   lifetime")
    for model, price in sorted(cost.PRICES.items(), key=lambda kv: kv[1].output):
        rest = cost.dollars(model, input=args.rest, output=args.output)
        times = cost.dollars(model, input=prefix + args.rest) / cost.dollars(model, input=1) / (prefix + args.rest)
        times = round(times) if prefix + args.rest else 1

        def month(per_day, a_token, rest=rest, times=times):
            return 30 * per_day * (prefix * a_token / 1_000_000 + rest) * times

        reach = args.per_day * (1 - args.kept)
        offers, fewer = cost.steady(args.per_day, model), cost.steady(reach, model)
        best = min(fewer, key=fewer.get)
        columns = (month(args.per_day, price.input), month(args.per_day, price.write or price.input),
                   month(args.per_day, min(offers.values())), month(reach, fewer[best]))  # fmt: skip
        warm = f"{'':>12}"
        if model.startswith("claude"):
            warm = f"{month(reach, min(fewer[best], cost.kept_warm(reach, model))):>12.2f}"
        print(f"{model:<20}" + "".join(f"{c:>12.2f}" for c in columns) + f"{warm}   {LIFETIMES[best]}")
    print("\nnever read: marked for the cache, but something in the prefix changes each time.\n"
          "cached: customers arrive at random, so some calls come too late and write again.\n"
          "+ warm: on Claude, a request without an answer renews the hour whenever nobody came in time.\n"
          "An estimate from prices read on 2026-12-25; thinking is billed as output, so count it there.")  # fmt: skip


def usage(args):
    store, ledger = state(opened(args.folder))
    day = 86_400
    midnight = int(dt.datetime.now(shops.TEHRAN).replace(hour=0, minute=0, second=0, microsecond=0).timestamp())
    for title, since in (("today", midnight), ("30 days", int(time.time()) - 30 * day)):
        print(title)
        for source, row in ledger.summary(since).items():
            line = f"  {source:<6} {row['answers']:>6} answers"
            if source == "model":
                line += (f"  in {row['input']}  cache read {row['cached']}  cache write {row['write']}"
                         f"  out {row['output']}  ${row['dollars']:.4f}")  # fmt: skip
            print(line)
            if source == "model":
                share, each, wrong = cost.health(row)
                print(f"         {share:.0%} of the input was read from the cache" + (f"; LOOK: {wrong}" if wrong else ""))
    print("kept answers:", {scope: f"{n} answers, {h or 0} hits" for scope, (n, h) in store.stats().items()} or "none")


def body_of(path):
    try:
        body = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        sys.exit(f"{path} is not a readable JSON file: {error}")
    if not isinstance(body, dict):
        sys.exit(f"{path} must hold the body of one request, a JSON object.")
    return body


def differ(args):
    if len(args.bodies) < 2:
        sys.exit("Two or more request bodies are needed, in the order they were sent.")
    bad = 0
    for one, two in zip(args.bodies, args.bodies[1:]):
        first, second = body_of(one), body_of(two)
        settings, found = prefix.compare(first, second)
        good = prefix.healthy(first, second)
        bad += not good
        print(f"{'ok  ' if good else 'STOP'}  {Path(one).name} -> {Path(two).name}")
        if settings:
            print(f"      differs: {', '.join(settings)}; keep it the same inside one conversation")
        if not found:
            print("      all of the first request is the start of the second")
            continue
        print(f"      the same for {found.shared} of {found.total} characters, then {found.path}")
        print(f"        first:  …{found.before!r}\n        second: …{found.after!r}")
        if found.hint and not good:
            print(f"      likely: {found.hint}")
        for title, marks in (("marks that can be read", found.kept), ("marks that are lost", found.broken)):
            if marks:
                print(f"      {title}: {', '.join(marks)}")
    return 1 if bad else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def command(name, run, *positional, live=False):
        sub = commands.add_parser(name)
        for each in positional:
            sub.add_argument(each)
        if live:
            sub.add_argument("--live", action="store_true", help="call the model (costs money)")
            sub.add_argument("--model", default=agent.MODEL, choices=[m for m in cost.PRICES if m.startswith("claude")])
        sub.set_defaults(run=run)
        return sub

    command("new", new, "folder")
    command("check", check, "folder")
    command("show", show, "folder", "question")
    asked = command("ask", ask, "folder", "question", live=True)
    asked.add_argument("--file", action="append", default=[], help="a customer's picture, video or voice (repeatable)")
    looked = command("open", open_file, "file")
    looked.add_argument("--to", default="", help="write the still pictures into this folder")
    looked.add_argument("--hear", action="store_true", help="write down the words (costs money)")
    looked.add_argument("--words", default="", help="names a machine hears wrong, with commas between them")
    command("test", test, "folder", live=True)
    command("learn", learn, "folder", "pairs", live=True)
    logged = command("log", log, "folder", "title")
    logged.add_argument("--kind", choices=KINDS, default=KINDS[0])
    for option in ("--what", "--why", "--ruled-out", "--watch"):
        logged.add_argument(option, default="")
    priced = command("cost", compare)
    for option, default in (("--shared", 1500), ("--own", 1500), ("--rest", 300), ("--output", 250), ("--per-day", 200)):
        priced.add_argument(option, type=int, default=default)
    priced.add_argument("--kept", type=float, default=0.3, help="share answered from kept answers, 0 to 1")
    command("usage", usage, "folder")
    compared = command("prefix", differ)
    compared.add_argument("bodies", nargs="+", help="JSON bodies of requests, in the order they were sent")
    args = parser.parse_args(argv)
    return args.run(args) or 0


if __name__ == "__main__":
    sys.exit(main())
