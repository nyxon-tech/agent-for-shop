"""What kind of question a message is; it decides which facts go along and whether the answer may be kept.

HOWTO is about using something and names no price and no person. GENERAL is about the shop. Everything else is
PERSONAL. In doubt a message is PERSONAL: that costs one more call and is never wrong.
"""

import re

from .text import plain

HOWTO, GENERAL, PERSONAL = "howto", "general", "personal"
MOST_CHARS = 160

_MINE = re.compile(
    # something of theirs: «سفارشم»، «رسید من»
    r"(?:سفارش|سرویس|اشتراک|لینک|اکانت|حساب|پول|رسید|پرداخت|تمدید|شارژ|تیکت|کیف پول|بسته|مرسوله|گوشی|یوزر|فاکتور|ادرس)"
    r"\s?(?:هام?|های)?\s?(?:م|مو|ام|مون|ما)\b|\bکدم\b|\bمن\b|خودم|دارم\b|داشتم|"
    # something that happened, or went wrong
    r"خریدم|خریده ا?م|زدم|کردم|گرفتم|دادم|فرستادم|ریختم|واریز|رسید\b|باقی|مونده|مانده|تموم|تمام ش|منقضی|انقضا|"
    r"نیومد|نیامد|نمیا|نرسید|نداد|کم شد|برگشت|بازگشت|پس بد|مرجوع|تایید ن|نشد|نمیش|نمی ش|نشون ن|نمی|قطع|وصل ن|کند|ضعیف|"
    r"مشکل|خراب|شکست|خطا|ارور|error|شکایت|کلاه|پشتیبان|ادمین|اپراتور|پیگیری|چی شد|چرا|"
    # an identifier or a link
    r"\d{5,}|@\w|://",
    re.I,
)
_SHOP = re.compile(
    r"قیمت|تعرفه|چند|چقدر|هزینه|پلن|محصول|لیست|بخر|خرید|موجود|رنگ|سایز|تست|رایگان|روش|درگاه|کارت|ارسال|پست|پیک|نمایندگی|"
    r"همکاری|عمده|کانال|سایت|گروه|پیج|اینستا|قوانین|قانون|گارانتی|ضمانت|معرفی|ساعت|کاربر|لوکیشن|شهر|تخفیف|تمدید|چطور|"
    r"چجور|چه جور|چگونه|کجا|چیه|چیست|یعنی|دارید|دارین|کدوم|کدام"
)
_USING = re.compile(
    r"نصب|دانلود|برنامه|نرم افزار|\bاپ\b|اپلیکیشن|اموزش|وارد کن|اضافه کن|اسکن|راه انداز|وصل|متصل|تنظیم|استفاده|شستشو|نگهداری|"
    r"ایفون|اندروید|ویندوز|\bمک\b|ios|iphone|android|windows|\bmac|\bqr\b",
    re.I,
)
_TRADE = re.compile(
    r"قیمت|تعرفه|چند|چقدر|هزینه|پلن|محصول|خرید|بخر|تخفیف|نمایند|همکاری|عمده|تست|رایگان|پرداخت|کارت|تمدید|تومان|تومن|ارسال|"
    r"کانال|سایت|گروه|پیج|اینستا|\bداری\b|دارین|دارید|\bهست|سرویس|لوکیشن|موجود|گارانتی|روش|درگاه|ساعت|فروش"
)
# The answer needs the numbers themselves, to compare them or to count with them.
_WEIGHS = re.compile(
    r"ارزان|ارزون|گران|گرون|صرفه|اقتصادی|بودجه|کمتر|بیشتر|بهترین|مناسب|پیشنهاد|فرق|تفاوت|مقایسه|تخفیف|تومان|تومن|هزار|"
    r"میلیون|روی هم|جمعا|کدوم|کدام"
)
_NUMBER = re.compile(r"\d|\b(?:دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده|بیست|سی|چهل|پنجاه|صد|دویست|پانصد)\b")
_WANTS = re.compile(r"\bمن (?=می ?خوا)")


def kind(question):
    said = _WANTS.sub("", plain(question))
    if not said or len(said) > MOST_CHARS or _MINE.search(said):
        return PERSONAL
    if _USING.search(said) and not _TRADE.search(said):
        return HOWTO
    return GENERAL if _SHOP.search(said) else PERSONAL


def weighs_prices(question):
    said = plain(question)
    return bool(_WEIGHS.search(said) or _NUMBER.search(said))
