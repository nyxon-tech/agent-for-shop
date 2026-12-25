# What the agent knows about the shop

Read this when you collect a shop's base information or connect its database.

## The files

`shopagent.py new FOLDER` copies them. Text in them is Persian; the headings are read by the program, so keep them.

| File | What it is | Who writes it |
| --- | --- | --- |
| `SHOP.md` | the base information, one heading per field | found from the shop's settings, corrected by the owner |
| `PRODUCTS.md` | id, name, price, what it is for, available | the shop's database when it has one |
| `TRAINING.md` | what you would tell a new colleague on the first day | the owner |
| `NOTES.md` | tone, answers and hand-over subjects learned from the person's own replies | the learning call, corrected by the owner |
| `NOTICES.md` | today's news, each with its last day | the owner |
| `READY.md` | fixed answers that need no model | the owner |
| `articles/` | one subject per file; given only when the question touches it | the owner or the guide |
| `QUESTIONS.md` | the test set | you, from real questions |
| `EVENTS.md` | what was decided, changed or broke, and why | whoever changed it |

## The fields of SHOP.md

| Field | Most characters | Needed before launch |
| --- | --- | --- |
| نام فروشگاه | 80 | yes |
| معرفی کوتاه | 500 | yes |
| کانال اطلاع‌رسانی | 300 | |
| سایت فروش | 300 | |
| آیدی پشتیبانی | 400 | yes |
| لینک‌های دیگر | 500 | |
| ساعت پاسخ‌گویی پشتیبان | 300 | |
| روش‌های پرداخت (names only) | 600 | yes |
| تحویل و ارسال | 600 | |
| مرحله‌های خرید (with the real button names) | 600 | yes |
| سوالات متداول | 2500 | |
| قوانین خرید | 1500 | |
| بازگشت پول و تعویض | 500 | |
| چه چیزی را پیشنهاد بدهد | 600 | |
| لحن پاسخ‌ها | 300 | |
| چیزهایی که نباید بگوید | 600 | |

«لحن پاسخ‌ها» and «چیزهایی که نباید بگوید» are *manner*: they shape every answer, also the shared kind. The rest is
knowledge.

## How to collect it

1. **Find before you ask.** Most of it already stands in the shop's settings, site, pinned posts or menu. Fill in what you
   find and say where it came from. An owner corrects a wrong line in a second and never fills in an empty form.
2. **Offer a sentence, not a blank.** Each template line is a ready sentence with `[…]` in it. A line that still holds
   `[…]` is never told to a customer, so a half-filled file is safe.
3. **Three states for each field** when you build a settings screen: *found* (kept in step with the shop), *own* (the owner's
   text wins), *off* (known, but not told).
4. **Ask in one go** for what only the owner knows: refunds, whom to recommend what, what must never be said, what goes to
   a person.
5. Never put in: card numbers, passwords, keys, a customer's name, another shop's price, a price outside `PRODUCTS.md`.

## With a real database

Replace `Shop.products` (and any field) with a read of the shop's own tables, at the moment of the question. Read, never
copy: a copied price is wrong the day after. Tell the model only what this customer could see and buy (open or closed
shop, products with those that are sold out named, active payment methods), with a limit (40 products, 8 for each category).

For a personal question add **the asking person's own facts and nobody else's**, looked up by the id of the session and
never by a name or number they typed: the last few orders with their state, the balance, up to five services.

## Sold out

A product with «موجود: خیر» is told by name with «فعلاً ناموجود», never with its price, and is never suggested. So nobody has to write it
into the questions and remember to take it out again.

## Notices

«اطلاع‌های مدیر» is the fastest way to teach the agent something: «ارسال شهرستان این هفته یک روز دیرتر». It wins over the other
facts, is told only when the message touches it, and leaves by itself at the end of its day in Tehran time.
