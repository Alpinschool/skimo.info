---
layout: home
lang: ar
is_home: true
translation_id: home
title: "SKIMO — تسلق الجبال والتجوال بالزلاجات حول العالم"
seo_title: "SKIMO — معارف تسلق الجبال بالزلاجات وسلامته ومساراته"
eyebrow: "مرجع دولي لتسلق الجبال بالزلاجات · النسخة العربية"
hero_title: "اكتشف عالم تسلق الجبال بالزلاجات"
hero_lede: "تعرّف على تسلق الجبال بالزلاجات حول العالم: وجهات الألب الشهيرة والمناطق الجبلية الأقل شهرة والمسارات والمعدات والتقنيات والسلامة والعلوم ومجتمع هذه الرياضة الدولي."
cta_primary: "ما وراء القمم الشهيرة"
cta_primary_url: /ar/beyond-the-peaks/
cta_secondary: "السلامة الجبلية"
cta_start: "ما تسلق الجبال بالزلاجات؟"
cta_english: "النسخة الكاملة بالإنجليزية"
hero_image: alpine-skimo-hero
destinations_heading: "وجهات جبلية مختارة"
permalink: /ar/
description: "تسلق الجبال والتجوال بالزلاجات حول العالم بالعربية: الوجهات والمسارات والسلامة من الانهيارات الثلجية والمعدات والعلوم ومسرد المصطلحات."
last_modified_at: 2026-12-27
published: false
---

{% capture live_pages %}{% include_cached live-pages.html %}{% endcapture %}
<section aria-labelledby="start-here-heading">
  <p class="eyebrow">ابدأ من هنا</p>
  <h2 id="start-here-heading">ما هو تسلق الجبال بالزلاجات؟</h2>
  <p>في تسلق الجبال بالزلاجات لا مصاعد. تثبّت أسفل زلاجتيك شريطين يُسمّيان «جلود التسلق» يمنعانك من الانزلاق إلى الخلف، فتصعد الجبل المكسو بالثلج بقوتك، ثم تنزل على ثلج طبيعي لم تمهّده الآلات. وحين يشتد الانحدار أو يعبر المسار نهرًا جليديًا، يأتي دور الكرامبون وفأس الجليد والحبل. ولهذه الرياضة سباقاتها أيضًا، واختصار اسمها بالإنجليزية skimo.</p>
  {% if live_pages contains "/ar/discover/" %}<p>وللبداية، اقرأ صفحة <a href="{{ '/ar/discover/' | relative_url }}">تعرّف على التجوال وتسلق الجبال بالزلاجات</a>.</p>{% endif %}
</section>

<section aria-labelledby="pillars-heading">
  <p class="eyebrow">الأقسام الرئيسية</p>
  <h2 id="pillars-heading">ماذا تجد في SKIMO؟</h2>
  {% assign all_sections = site.data.navigation.ar.primary | concat: site.data.navigation.ar.secondary %}
  {% include live-nav.html items=all_sections %}
  {% if nav_items.size < all_sections.size %}<p>انطلقت النسخة العربية حديثًا، وننشر صفحاتها تباعًا. وإلى أن تكتمل، يمكنك قراءة هذه الأقسام كلها <a href="{{ '/' | relative_url }}" hreflang="en">بالإنجليزية</a> أو <a href="{{ '/de/' | relative_url }}" hreflang="de">الألمانية</a> أو <a href="{{ '/fr/' | relative_url }}" hreflang="fr">الفرنسية</a>.</p>{% endif %}
  <div class="grid grid--3">
  <article class="card">
    <div class="card__body">
      <p class="eyebrow">اكتشاف جبال العالم</p>
      <h3 class="card__title"><a href="{{ '/ar/beyond-the-peaks/' | relative_url }}">ما وراء القمم الشهيرة</a></h3>
      <p class="card__excerpt">بحث منهجي عبر ست قارات يربط مراكز الألب المعروفة بمناطق ناشئة وأقل شهرة ونائية لتسلق الجبال بالزلاجات.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/beyond-the-peaks/' | relative_url }}">استكشف المناطق &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">سلامة قائمة على الأدلة</p>
      <h3 class="card__title"><a href="{{ '/ar/safety/' | relative_url }}">السلامة الجبلية</a></h3>
      <p class="card__excerpt">تمييز تضاريس الانهيارات وطبقات الغطاء الثلجي ومقياس الخطر EAWS والتنقل على الأنهار الجليدية وإنقاذ الرفاق واتخاذ قرارات منظمة بشأن المخاطر.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/safety/' | relative_url }}">السلامة الجبلية &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">التعلم والمعدات</p>
      <h3 class="card__title"><a href="{{ '/ar/learn/' | relative_url }}">مركز التعلم والمعدات</a></h3>
      <p class="card__excerpt">تدرج منظم من أول صعود بجلود التسلق وانعطاف الركلة إلى التحويل في الجبال، مع مراجع موضوعية لمعدات التجوال.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/learn/' | relative_url }}">التعلم</a><a href="{{ '/ar/equipment/' | relative_url }}">المعدات &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">مرجع جغرافي</p>
      <h3 class="card__title"><a href="{{ '/ar/map/' | relative_url }}">الخريطة العالمية وقاعدة المسارات</a></h3>
      <p class="card__excerpt">خريطة تفاعلية بإحداثيات WGS84 متحقق منها ومرشحات للتصنيف وملفات تاريخية للمسارات، منفصلة عن نشرات الثلج الآنية.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/map/' | relative_url }}">الخريطة العالمية</a><a href="{{ '/ar/routes/' | relative_url }}">المسارات &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">العلوم والأداء</p>
      <h3 class="card__title"><a href="{{ '/ar/research/' | relative_url }}">العلوم والتدريب</a></h3>
      <p class="card__excerpt">تحوّل الثلج ورصد الغلاف الجليدي وفسيولوجيا التحمل الهوائي والميكانيكا الحيوية للصعود ومبادئ التدريب المنظم.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/research/' | relative_url }}">الأبحاث</a><a href="{{ '/ar/training/' | relative_url }}">التدريب &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">مراجع ومنافسات</p>
      <h3 class="card__title"><a href="{{ '/ar/competitions/' | relative_url }}">المنافسات والمسرد</a></h3>
      <p class="card__excerpt">صيغ سباقات ISMF والظهور الأولمبي الأول في ميلانو كورتينا 2026 ومسرد تقني بالمقابلات الإنجليزية والألمانية والفرنسية.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/competitions/' | relative_url }}">المنافسات</a><a href="{{ '/ar/glossary/' | relative_url }}">المسرد &rarr;</a></div>
    </div>
  </article>
  </div>
</section>
