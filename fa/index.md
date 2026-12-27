---
layout: home
lang: fa
is_home: true
translation_id: home
title: "SKIMO — اسکی کوهستان و اسکی تورینگ در سراسر جهان"
seo_title: "SKIMO — دانش، ایمنی و مسیرهای اسکی کوهستان"
eyebrow: "مرجع بین‌المللی اسکی کوهستان · نسخهٔ فارسی"
hero_title: "دنیای اسکی کوهستان را بشناسید"
hero_lede: "از مقصدهای نامدار آلپ تا کوهستان‌هایی که کمتر کسی می‌شناسد: اینجا از مسیرها، تجهیزات، تکنیک، ایمنی و علم اسکی کوهستان می‌خوانید و با جامعهٔ جهانی این رشته آشنا می‌شوید."
cta_primary: "فراتر از قله‌های نامدار"
cta_primary_url: /fa/beyond-the-peaks/
cta_secondary: "ایمنی کوهستان"
cta_start: "اسکی کوهستان چیست؟"
cta_english: "نسخهٔ کامل انگلیسی"
hero_image: alpine-skimo-hero
destinations_heading: "مقصدهای برگزیده"
permalink: /fa/
description: "مرجع فارسی اسکی کوهستان و اسکی تورینگ در سراسر جهان: مقصدها، مسیرها، ایمنی در برابر بهمن، تجهیزات، علم و واژه‌نامهٔ فنی."
last_modified_at: 2026-12-27
published: true
language_reviewed: 2026-12-27
---

{% capture live_pages %}{% include_cached live-pages.html %}{% endcapture %}
<section aria-labelledby="start-here-heading">
  <p class="eyebrow">از اینجا شروع کنید</p>
  <h2 id="start-here-heading">اسکی کوهستان چیست؟</h2>
  <p>اسکی کوهستان یعنی با اسکی و با نیروی خودتان از کوه برفی بالا بروید و بعد با اسکی پایین بیایید، بدون تله‌کابین یا هر بالابر دیگری. هنگام صعود، زیر اسکی‌ها نواری به نام «پوست» می‌چسبانید که نمی‌گذارد به عقب سُر بخورید. پایین آمدن هم روی برف طبیعی و کوبیده‌نشده است. شکلی از این کار که از نظر فنی ساده‌تر است «اسکی تورینگ» نام دارد. اسکی کوهستان به زمین‌های دشوارتر هم می‌رسد: در شیب‌های تند یا یخ‌زده کرامپون (دندانه‌های فلزی تیز زیر بوت) و کلنگ کوهنوردی به کار می‌آید و روی یخچال‌های طبیعی، طناب. در ایران این رشته را «کوهنوردی با اسکی» هم می‌نامند. نام انگلیسی‌اش ski mountaineering است که به‌کوتاهی skimo هم گفته می‌شود. اسکی کوهستان مسابقه هم دارد.</p>
  {% if live_pages contains "/fa/discover/" %}<p>برای شروع، صفحهٔ <a href="{{ '/fa/discover/' | relative_url }}">آشنایی با اسکی تورینگ و اسکی کوهستان</a> را بخوانید.</p>{% endif %}
</section>

<section aria-labelledby="pillars-heading">
  <p class="eyebrow">بخش‌های اصلی</p>
  <h2 id="pillars-heading">در SKIMO چه می‌خوانید؟</h2>
  {% assign all_sections = site.data.navigation.fa.primary | concat: site.data.navigation.fa.secondary %}
  {% include live-nav.html items=all_sections %}
  {% if nav_items.size < all_sections.size %}<p>نسخهٔ فارسی تازه راه افتاده است و صفحه‌هایش یکی‌یکی منتشر می‌شوند. هر بخشی که پیوند ندارد هنوز به فارسی منتشر نشده است؛ فعلاً می‌توانید آن را به <a href="{{ '/' | relative_url }}" hreflang="en">انگلیسی</a>، <a href="{{ '/de/' | relative_url }}" hreflang="de">آلمانی</a> یا <a href="{{ '/fr/' | relative_url }}" hreflang="fr">فرانسوی</a> بخوانید.</p>{% endif %}
  <div class="grid grid--3">
  <article class="card">
    <div class="card__body">
      <p class="eyebrow">کشف کوهستان‌های جهان</p>
      <h3 class="card__title"><a href="{{ '/fa/beyond-the-peaks/' | relative_url }}">فراتر از قله‌های نامدار</a></h3>
      <p class="card__excerpt">در شش قاره، قدم‌به‌قدم، سراغ مقصدهای اسکی کوهستان می‌رویم؛ از مراکز نامدار آلپ تا منطقه‌های دورافتاده، کمترشناخته‌شده یا نوظهور در این رشته.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/beyond-the-peaks/' | relative_url }}">گشتی در کوهستان‌ها &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">ایمنی بر پایهٔ شواهد</p>
      <h3 class="card__title"><a href="{{ '/fa/safety/' | relative_url }}">ایمنی کوهستان</a></h3>
      <p class="card__excerpt">از شناخت زمین بهمن‌خیز و لایه‌های تودهٔ برف تا مقیاس اروپایی خطر بهمن (EAWS)، پیمایش یخچال‌های طبیعی و امداد و نجات همراهانی که زیر بهمن می‌مانند؛ و اینکه چطور با روشی منظم خطر را بسنجیم و تصمیم بگیریم.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/safety/' | relative_url }}">ایمنی کوهستان &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">آموزش و تجهیزات</p>
      <h3 class="card__title"><a href="{{ '/fa/learn/' | relative_url }}">مرکز آموزش و راهنمای تجهیزات</a></h3>
      <p class="card__excerpt">گام‌به‌گام پیش بروید، از نخستین صعود با پوست و کیک‌ترن (عوض کردن جهت در شیب تند) تا تغییر وضعیت تجهیزات از صعود به فرود در کوهستان. تجهیزات اسکی تورینگ را هم از مرجعی بی‌طرف بشناسید.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/learn/' | relative_url }}">آموزش</a><a href="{{ '/fa/equipment/' | relative_url }}">تجهیزات &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">مرجع جغرافیایی</p>
      <h3 class="card__title"><a href="{{ '/fa/map/' | relative_url }}">نقشهٔ تعاملی و بانک مسیرها</a></h3>
      <p class="card__excerpt">مقصدهای جهان را با مختصات جغرافیایی تأییدشده (WGS84) روی نقشه ببینید، بر پایهٔ رده‌بندی، مثلاً شناخته‌شده یا نوظهور، جدا کنید و پیشینهٔ مسیرها را بخوانید. گزارش لحظه‌ای برف و بهمن در این بخش نیست.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/map/' | relative_url }}">نقشهٔ تعاملی</a><a href="{{ '/fa/routes/' | relative_url }}">مسیرها &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">علم و آمادگی</p>
      <h3 class="card__title"><a href="{{ '/fa/research/' | relative_url }}">علم و تمرین</a></h3>
      <p class="card__excerpt">برف چگونه دگرگون می‌شود، برف و یخ کرهٔ زمین (یخ‌کره) را چطور پایش می‌کنند، استقامت هوازی چگونه شکل می‌گیرد، بدن در صعود چطور حرکت می‌کند و تمرین منظم چه اصولی دارد.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/research/' | relative_url }}">علم و پژوهش</a><a href="{{ '/fa/training/' | relative_url }}">تمرین &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">مسابقه و اصطلاحات</p>
      <h3 class="card__title"><a href="{{ '/fa/competitions/' | relative_url }}">مسابقات و واژه‌نامه</a></h3>
      <p class="card__excerpt">با ماده‌های مسابقات فدراسیون بین‌المللی اسکی کوهستان (ISMF) و نخستین حضور این رشته در المپیک زمستانی میلان–کورتینا ۲۰۲۶ آشنا شوید و برابر انگلیسی، آلمانی و فرانسوی اصطلاحات فنی را در واژه‌نامه پیدا کنید.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/competitions/' | relative_url }}">مسابقات</a><a href="{{ '/fa/glossary/' | relative_url }}">واژه‌نامه &rarr;</a></div>
    </div>
  </article>
  </div>
</section>
