<p align="center">
  <img src="./assets/readme/hero-fa.svg" width="100%" alt="ایجنت فروشگاه. فروشگاه را یادش بدهید؛ جوابش درست باشد و خرجش کم. رسید چهار سوال: سلام، جواب از کد، رایگان؛ ساعت کارتون چیه، پاسخ آماده، رایگان؛ روش پرداخت چیه، جواب نگه‌داشته، رایگان؛ به شیراز کی می‌رسه، مدل، ۰٫۰۰۰۱۹ دلار.">
</p>

<p align="center"><a href="./README.md">English</a> · <b>فارسی</b></p>

<div dir="rtl">

**یک اسکیل کامل برای ساختن ایجنت هوش مصنوعیِ یک فروشگاه.** اطلاعات فروشگاه را از چند فایل مارک‌داون می‌خواند، از حرف‌های خود مدیر یاد می‌گیرد، فارسی جواب می‌دهد، عکس و ویدیو و ویس مشتری را هم می‌فهمد، هر جا لازم باشد گفتگو را به آدم می‌سپارد و فقط برای سوالی پول مدل می‌دهد که قبلاً کسی نپرسیده است.

هر چه نیکسون موقع ساختن چنین سیستمی برای چند صد فروشگاه یاد گرفت این‌جاست: متن دستورها، کد، آزمون‌ها، و ثبت این‌که چه تصمیمی گرفته شد و چه چیزی جواب نداد.

</div>

<a name="why"></a>
<h2><img src="./assets/readme/head-why-fa.svg" width="100%" alt="چرا این‌قدر کم‌خرج است"></h2>

<div dir="rtl">

بیشتر سوال‌ها اصلاً به مدل نمی‌رسند. سلام را خود کد جواب می‌دهد، سوال ثابت را پاسخی که فروشگاه نوشته، و سوال تکراری را همان جوابی که دفعهٔ قبل نگه داشته شده. قیمتِ داخل جوابِ نگه‌داشته همان لحظهٔ ارسال پر می‌شود، پس هیچ‌وقت کهنه نیست.

آن‌چه به مدل می‌رسد هم هر بار با همان متن شروع می‌شود و سرویس هوش مصنوعی آن بخش را با یک‌دهم قیمت یا کمتر از کش می‌خواند (کش رید):

</div>

<p align="center">
  <img src="./assets/readme/prompt-order-fa.svg" width="100%" alt="سه درخواست به اندازهٔ واقعی. سوال اول: قوانین، فروشگاه، یادداشت و سوال همه پول می‌خواهد. سوال بعدی: همه‌چیز جز سوال از کش خوانده می‌شود. اگر ساعت بالای متن باشد هیچ‌چیز یکی نیست و همه‌اش دوباره پول می‌خواهد.">
</p>

<div dir="rtl">

کافی است یک چیز متغیر مثل ساعت یا نام مشتری بالای متن بیاید تا هر درخواست قیمت کامل بدهد. این اسکیل ترتیب درست را می‌چیند، عمر کش را از روی رفت‌وآمد فروشگاه انتخاب می‌کند و ثابت می‌کند که بخش مشترک تکان نمی‌خورد. اگر برنامه‌ای دارید که چیزی از کش نمی‌خواند، <span dir="ltr">`shopagent.py prefix`</span> دو درخواستش را مقایسه می‌کند و اولین جای متفاوت را نشان می‌دهد.

هزینهٔ تقریبی یک ماه، برای روزی ۳۰۰ سوال (۳۳۰۰ توکن ورودی و ۲۵۰ توکن خروجی):

| مدل | بدون کش | با کش | با جواب‌های نگه‌داشته |
| --- | ---: | ---: | ---: |
| Claude Haiku 5.5 | <span dir="ltr">$4.09</span> | <span dir="ltr">$1.67</span> | <span dir="ltr">$1.17</span> |
| Claude Sonnet 5.6 | <span dir="ltr">$81.90</span> | <span dir="ltr">$30.60</span> | <span dir="ltr">$21.43</span> |
| Claude Opus 5.6 | <span dir="ltr">$163.80</span> | <span dir="ltr">$61.20</span> | <span dir="ltr">$42.86</span> |

این عددها برآورد <span dir="ltr">`shopagent.py cost`</span> از قیمت‌های ۴ دی ۱۴۰۵ است، با این فرض که ۳۰٪ سوال‌ها قبلاً جواب گرفته‌اند. توکنِ فکر کردن مدل هم مثل خروجی حساب می‌شود و به این اضافه می‌شود.

</div>

<a name="install"></a>
<h2><img src="./assets/readme/head-install-fa.svg" width="100%" alt="نصب"></h2>

<div dir="rtl">

**در Claude Code**، به شکل پلاگین:

</div>

```text
/plugin marketplace add nyxon-tech/agent-for-shop
/plugin install agent-for-shop@agent-for-shop
```

<div dir="rtl">

**دستی**، برای هر ایجنتی که اسکیل می‌خواند: پوشهٔ <span dir="ltr">`skills/agent-for-shop`</span> را در پوشهٔ اسکیل‌هایش کپی کنید (مثلاً <span dir="ltr">`~/.claude/skills/agent-for-shop`</span>) و یک گفتگوی تازه باز کنید.

اسکریپت‌ها فقط پایتون ۳٫۱۰ به بالا می‌خواهند. برای جواب واقعی مدل، <span dir="ltr">`pip install anthropic`</span> و کلید خودتان در محیط سیستم هم لازم است. باز کردن ویدیو و ویس <span dir="ltr">`pip install av pillow`</span> می‌خواهد و شنیدن آن‌ها <span dir="ltr">`GEMINI_API_KEY`</span>.

</div>

<a name="first-shop"></a>
<h2><img src="./assets/readme/head-first-shop-fa.svg" width="100%" alt="اولین فروشگاه"></h2>

<div dir="rtl">

با زبان خودتان بگویید:

> یه مغازه لوازم چرم دارم به اسم «چرم آذر». یه پشتیبان هوشمند بساز که جواب مشتری‌ها رو بده. سایتمون … هست، کیف پول … تومن …

ایجنت پوشهٔ فروشگاه را می‌سازد، چیزهایی را که گفتید پر می‌کند و فقط کمبودها را می‌پرسد. با دست هم همین چند دستور است:

</div>

```bash
cd skills/agent-for-shop/scripts
python3 shopagent.py new   ~/my-shop
python3 shopagent.py check ~/my-shop
python3 shopagent.py show  ~/my-shop "روش پرداخت چیه؟"
python3 shopagent.py test  ~/my-shop
python3 shopagent.py test  ~/my-shop --live
```

<div dir="rtl">

به ترتیب: ساخت فایل‌های فروشگاه، دیدن کمبودها، دیدن دقیقِ متنی که مدل می‌خواند، آزمون رایگانِ مسیر سوال‌ها، و آزمون جواب‌های واقعی که هزینه دارد.

اگر می‌خواهید قبل از پر کردن چیزی کارش را ببینید، قهوه‌فروشیِ ساختگیِ <span dir="ltr">`assets/example-shop`</span> آماده است.

</div>

<a name="files"></a>
<h2><img src="./assets/readme/head-files-fa.svg" width="100%" alt="ایجنت چه چیزهایی می‌داند"></h2>

<div dir="rtl">

همهٔ دانسته‌های ایجنت در فایل‌هایی است که خود مدیر هم می‌تواند بخواند و اصلاح کند:

| فایل | داخلش چیست |
| --- | --- |
| <span dir="ltr">`SHOP.md`</span> | اطلاعات پایه: نام، لینک‌ها، ساعت کار، پرداخت، ارسال، مرحله‌های خرید، بازگشت پول، لحن |
| <span dir="ltr">`PRODUCTS.md`</span> | محصولات و قیمت امروز؛ یا خواندن از پایگاه دادهٔ خود فروشگاه |
| <span dir="ltr">`TRAINING.md`</span> | حرفی که روز اول به یک همکار تازه می‌زنید |
| <span dir="ltr">`NOTES.md`</span> | لحن و پاسخ‌هایی که از جواب‌های خود مدیر یاد گرفته شده |
| <span dir="ltr">`NOTICES.md`</span> | خبر این روزها، هر کدام با تاریخ پایان |
| <span dir="ltr">`READY.md`</span> | پاسخ‌های ثابت که مدل نمی‌خواهند |
| <span dir="ltr">`articles/`</span> | هر موضوع یک فایل؛ فقط وقتی سوال به آن ربط دارد داده می‌شود |
| <span dir="ltr">`QUESTIONS.md`</span> | سوال‌های آزمون |
| <span dir="ltr">`EVENTS.md`</span> | ثبت وقایع: چه تصمیمی گرفته شد، چه چیزی عوض یا خراب شد، چرا، و چه چیزی جواب نداد |

خطی که هنوز <span dir="ltr">`[…]`</span> دارد به مشتری گفته نمی‌شود، پس پوشهٔ نیمه‌پر هم خطری ندارد.

</div>

<a name="inside"></a>
<h2><img src="./assets/readme/head-inside-fa.svg" width="100%" alt="داخل مخزن چیست"></h2>

<div dir="rtl">

| بخش | چیست |
| --- | --- |
| [هفت قدم](./skills/agent-for-shop/SKILL.md) | راه کامل از پوشهٔ خالی تا جواب دادن به مشتری، و قاعده‌های همیشگی |
| [کش](./skills/agent-for-shop/references/caching.md) | هر دو کش، قیمت زنده، عددهای Claude و OpenAI و بقیه، و درست کردن برنامه‌ای که کش رید آن صفر است |
| [ایجنت ابزاردار](./skills/agent-for-shop/references/tool-loops.md) | ایجنتی که با ابزار کار می‌کند و توکن زیاد می‌سوزاند، و راه ارزان کردنش |
| [اطلاعات فروشگاه](./skills/agent-for-shop/references/shop-facts.md) و [آموزش](./skills/agent-for-shop/references/learning.md) | جمع کردن اطلاعات و یادگیری از جواب‌های مدیر |
| [متن دستورها](./skills/agent-for-shop/references/prompt.md) | شانزده قانون ایجنت و دلیل هر کدام |
| [سپردن به آدم](./skills/agent-for-shop/references/handover.md) و [ایمنی](./skills/agent-for-shop/references/safety.md) | کی باید کنار برود؛ حریم خصوصی و پول |
| [عکس، ویدیو و ویس](./skills/agent-for-shop/references/media.md) | فهمیدن فایل‌هایی که مشتری می‌فرستد، و اینکه کدام سرویس فارسی را بهتر می‌شنود |
| [مدل و هزینه](./skills/agent-for-shop/references/models-and-cost.md) | مقایسهٔ مدل‌ها، قیمت‌ها، یک درگاه برای چند فروشگاه |
| [دستیار مدیر](./skills/agent-for-shop/references/admin-agent.md) | دستیاری که با اجازهٔ مدیر کار هم انجام می‌دهد |
| [معماری](./skills/agent-for-shop/references/architecture.md) و [آزمون](./skills/agent-for-shop/references/testing.md) | وصل کردن به ربات یا سایت، و امتحان قبل از مشتری |
| [تصمیم‌ها](./skills/agent-for-shop/references/decisions.md) | چه تصمیمی گرفته شد و چه چیزی امتحان و کنار گذاشته شد |
| [کد](./skills/agent-for-shop/scripts/shopkit) | قطعه‌های آماده برای استفاده یا بردن به برنامهٔ خودتان |

متن راهنماها انگلیسی است تا همهٔ ایجنت‌ها خوب بخوانند؛ هر چه مشتری یا مدیر می‌بیند فارسی است.

</div>

<a name="checked"></a>
<h2><img src="./assets/readme/head-checked-fa.svg" width="100%" alt="چه چیزی آزمایش شده"></h2>

<div dir="rtl">

- ۶۲ آزمون روی پایتون ۳٫۱۱، ۳٫۱۲ و ۳٫۱۳ قبول است.
- درخواست به Claude با کتابخانهٔ رسمی <span dir="ltr">`anthropic`</span> و یک سرور ساختگی سنجیده شده است؛ درخواست به OpenAI فقط با تعریف‌های کتابخانهٔ رسمی <span dir="ltr">`openai`</span> سنجیده شده است.
- دو کار آزمایشی به ایجنتی داده شد که فقط همین اسکیل را داشت: ساخت فروشگاه از یک پیام، و رباتی که کشش هیچ‌وقت خوانده نمی‌شد. هر جا گیر کرد، اصلاح شد.
- **هنوز آزمایش نشده:** جواب واقعی و پولیِ مدل، یا یک ویس واقعی، از راه همین نسخهٔ کد. خود این روش در یک پشتیبانی فعال، ویس واقعی فارسی را درست شنیده است. قبل از مشتری‌ها، <span dir="ltr">`test --live`</span> را با سوال‌های خودتان اجرا کنید.

**مجوز:** [مجوز آزاد <span dir="ltr">MIT</span>](./LICENSE)، © ۲۰۲۶ نیکسون. استفاده کنید، تغییر دهید و به اشتراک بگذارید، حتی در کار پولی؛ فقط متن کپی‌رایت را نگه دارید. نام و لوگوی نیکسون جزو این مجوز نیست. تصویرها با فونت وزیرمتن (مجوز آزاد SIL OFL) و با <span dir="ltr">[`tools/readme_art.py`](./tools/readme_art.py)</span> کشیده شده‌اند.

</div>

<p align="center">
  <a href="https://nyxon.tech"><img src="./assets/readme/powered-by-nyxon-fa.svg" width="250" alt="قدرت‌گرفته از نیکسون"></a>
</p>
