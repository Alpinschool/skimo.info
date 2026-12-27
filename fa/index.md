---
layout: home
lang: fa
is_home: true
translation_id: home
title: "SKIMO — اسکی کوهستان و اسکی تورینگ در سراسر جهان"
seo_title: "SKIMO — دانش، ایمنی و مسیرهای اسکی کوهستان"
eyebrow: "مرجع بین‌المللی اسکی کوهستان · نسخهٔ فارسی"
hero_title: "دنیای اسکی کوهستان را کشف کنید"
hero_lede: "اسکی کوهستان را در سراسر جهان بشناسید: مقصدهای نامدار آلپ، کوهستان‌های کمترشناخته، مسیرها، تجهیزات، تکنیک، ایمنی، علم و جامعهٔ جهانی این رشته."
cta_primary: "فراتر از قله‌های نامدار"
cta_primary_url: /fa/beyond-the-peaks/
cta_secondary: "ایمنی کوهستان"
cta_start: "اسکی کوهستان چیست؟"
cta_english: "نسخهٔ کامل به انگلیسی"
hero_image: alpine-skimo-hero
destinations_heading: "مقصدهای برگزیده"
permalink: /fa/
description: "اسکی کوهستان و اسکی تورینگ در سراسر جهان به زبان فارسی: مقصدها، مسیرها، ایمنی بهمن، تجهیزات، علم و واژه‌نامهٔ فنی."
last_modified_at: 2026-12-27
published: false
---

{% capture live_pages %}{% include_cached live-pages.html %}{% endcapture %}
<section aria-labelledby="start-here-heading">
  <p class="eyebrow">از اینجا شروع کنید</p>
  <h2 id="start-here-heading">اسکی کوهستان چیست؟</h2>
  <p>در اسکی کوهستان خبری از بالابر نیست. زیر اسکی نواری به نام «پوست» می‌چسبانید که نمی‌گذارد به عقب سُر بخورید، با پای خودتان از کوه برفی بالا می‌روید و بعد روی برف طبیعی و کوبیده‌نشده پایین می‌آیید. هر جا شیب تند شود یا مسیر از یخچال بگذرد، نوبت کرامپون، کلنگ و طناب است. این ورزش مسابقه هم دارد و در انگلیسی کوتاه‌شدهٔ نامش skimo است.</p>
  {% if live_pages contains "/fa/discover/" %}<p>برای شروع، صفحهٔ <a href="{{ '/fa/discover/' | relative_url }}">آشنایی با اسکی تورینگ و اسکی کوهستان</a> را بخوانید.</p>{% endif %}
</section>

<section aria-labelledby="pillars-heading">
  <p class="eyebrow">بخش‌های اصلی</p>
  <h2 id="pillars-heading">در SKIMO چه چیزهایی پیدا می‌کنید؟</h2>
  {% assign all_sections = site.data.navigation.fa.primary | concat: site.data.navigation.fa.secondary %}
  {% include live-nav.html items=all_sections %}
  {% if nav_items.size < all_sections.size %}<p>نسخهٔ فارسی تازه راه افتاده است و صفحه‌هایش یکی‌یکی منتشر می‌شوند. تا کامل شود، همهٔ این بخش‌ها را می‌توانید به <a href="{{ '/' | relative_url }}" hreflang="en">انگلیسی</a>، <a href="{{ '/de/' | relative_url }}" hreflang="de">آلمانی</a> یا <a href="{{ '/fr/' | relative_url }}" hreflang="fr">فرانسوی</a> بخوانید.</p>{% endif %}
  <div class="grid grid--3">
  <article class="card">
    <div class="card__body">
      <p class="eyebrow">کشف کوهستان‌های جهان</p>
      <h3 class="card__title"><a href="{{ '/fa/beyond-the-peaks/' | relative_url }}">فراتر از قله‌های نامدار</a></h3>
      <p class="card__excerpt">جست‌وجوی منظم در شش قاره؛ از مراکز شناخته‌شدهٔ آلپ تا کوهستان‌های نوظهور، کمترشناخته و دورافتادهٔ اسکی کوهستان.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/beyond-the-peaks/' | relative_url }}">کشف کوهستان‌ها &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">ایمنی بر پایهٔ شواهد</p>
      <h3 class="card__title"><a href="{{ '/fa/safety/' | relative_url }}">ایمنی کوهستان</a></h3>
      <p class="card__excerpt">شناخت زمین بهمن‌خیز، لایه‌بندی تودهٔ برف، مقیاس خطر EAWS، پیمایش یخچال، امداد و نجات همراهان و تصمیم‌گیری منظم دربارهٔ خطر.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/safety/' | relative_url }}">ایمنی کوهستان &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">آموزش و تجهیزات</p>
      <h3 class="card__title"><a href="{{ '/fa/learn/' | relative_url }}">مرکز آموزش و تجهیزات</a></h3>
      <p class="card__excerpt">مسیری گام‌به‌گام از نخستین صعود با پوست و کیک‌ترن تا تغییر وضعیت در کوهستان، همراه با مرجع بی‌طرف تجهیزات تورینگ.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/learn/' | relative_url }}">آموزش</a><a href="{{ '/fa/equipment/' | relative_url }}">تجهیزات &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">مرجع جغرافیایی</p>
      <h3 class="card__title"><a href="{{ '/fa/map/' | relative_url }}">نقشهٔ جهان و بانک مسیرها</a></h3>
      <p class="card__excerpt">نقشهٔ تعاملی با مختصات راستی‌آزمایی‌شدهٔ WGS84، فیلتر رده‌بندی و معرفی تاریخی مسیرها؛ جدا از پیش‌بینی زندهٔ برف و بهمن.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/map/' | relative_url }}">نقشهٔ جهان</a><a href="{{ '/fa/routes/' | relative_url }}">مسیرها &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">علم و عملکرد</p>
      <h3 class="card__title"><a href="{{ '/fa/research/' | relative_url }}">علم و تمرین</a></h3>
      <p class="card__excerpt">دگردیسی برف، پایش یخ‌کره، فیزیولوژی استقامت هوازی، بیومکانیک صعود و اصول تمرین منظم.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/research/' | relative_url }}">پژوهش</a><a href="{{ '/fa/training/' | relative_url }}">تمرین &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">مرجع و مسابقه</p>
      <h3 class="card__title"><a href="{{ '/fa/competitions/' | relative_url }}">مسابقات و واژه‌نامه</a></h3>
      <p class="card__excerpt">قالب‌های مسابقهٔ ISMF، نخستین حضور در المپیک میلان–کورتینا ۲۰۲۶ و واژه‌نامهٔ فنی با برابرهای انگلیسی، آلمانی و فرانسوی.</p>
      <div class="card__footer"><a data-cta href="{{ '/fa/competitions/' | relative_url }}">مسابقات</a><a href="{{ '/fa/glossary/' | relative_url }}">واژه‌نامه &rarr;</a></div>
    </div>
  </article>
  </div>
</section>
