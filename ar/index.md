---
layout: home
lang: ar
is_home: true
translation_id: home
title: "SKIMO — التجوال وتسلق الجبال بالزلاجات حول العالم"
seo_title: "SKIMO — تسلق الجبال بالزلاجات: المعرفة والسلامة والمسارات"
eyebrow: "مرجع دولي في تسلق الجبال بالزلاجات · النسخة العربية"
hero_title: "اكتشف عالم تسلق الجبال بالزلاجات"
hero_lede: "تعرّف على تسلق الجبال بالزلاجات (skimo) حول العالم، من الوجهات الجبلية الشهيرة إلى جبال لا يعرفها كثيرون. واقرأ عن المسارات والمعدات والتقنيات، وعن السلامة والعلوم، وعن المجتمع الدولي لهذه الرياضة."
cta_primary: "ما وراء القمم الشهيرة"
cta_primary_url: /ar/beyond-the-peaks/
cta_secondary: "السلامة الجبلية"
cta_start: "ما هو تسلق الجبال بالزلاجات؟"
cta_english: "النسخة الكاملة بالإنجليزية"
hero_image: alpine-skimo-hero
destinations_heading: "وجهات جبلية مختارة"
permalink: /ar/
description: "مرجع بالعربية في التجوال وتسلق الجبال بالزلاجات حول العالم: الوجهات والمسارات، والسلامة من الانهيارات الثلجية، والمعدات والعلوم، ومسرد للمصطلحات."
last_modified_at: 2026-12-27
published: false
---

{% capture live_pages %}{% include_cached live-pages.html %}{% endcapture %}
<section aria-labelledby="start-here-heading">
  <p class="eyebrow">ابدأ من هنا</p>
  <h2 id="start-here-heading">ما هو تسلق الجبال بالزلاجات؟</h2>
  <p>في تسلق الجبال بالزلاجات لا مصعد يحملك إلى القمة. تثبّت أسفل زلاجتيك شريطين يُسمّيان «جلود التسلق» يمنعانهما من الانزلاق إلى الخلف، فتصعد الجبل المكسو بالثلج بقوة جسدك. وفي الأعلى تنزع الجلود، ثم تنزل متزلجًا على ثلج طبيعي لم تمهّده الآلات. وحين يشتد الانحدار أو يعبر المسار نهرًا جليديًا، يأتي دور الحبل وفأس الجليد والكرامبون، أي الأشواك المعدنية التي تُثبَّت تحت الحذاء. وللرياضة سباقاتها أيضًا، ويُختصر اسمها بالإنجليزية إلى skimo، وقد يُكتب بالعربية «سكيمو».</p>
  {% if live_pages contains "/ar/discover/" %}<p>إن كنت جديدًا على هذه الرياضة، فابدأ بصفحة <a href="{{ '/ar/discover/' | relative_url }}">تعرّف على تسلق الجبال بالزلاجات</a>.</p>{% endif %}
</section>

<section aria-labelledby="pillars-heading">
  <p class="eyebrow">الأقسام الرئيسية</p>
  <h2 id="pillars-heading">ماذا تجد في SKIMO؟</h2>
  {% assign all_sections = site.data.navigation.ar.primary | concat: site.data.navigation.ar.secondary %}
  {% include live-nav.html items=all_sections %}
  {% if nav_items.size < all_sections.size %}<p>انطلقت النسخة العربية حديثًا، وننشر صفحاتها تباعًا. وإلى أن تكتمل، يمكنك قراءة الأقسام أدناه كلها <a href="{{ '/' | relative_url }}" hreflang="en">بالإنجليزية</a> أو <a href="{{ '/de/' | relative_url }}" hreflang="de">الألمانية</a> أو <a href="{{ '/fr/' | relative_url }}" hreflang="fr">الفرنسية</a>.</p>{% endif %}
  <div class="grid grid--3">
  <article class="card">
    <div class="card__body">
      <p class="eyebrow">اكتشاف جبال العالم</p>
      <h3 class="card__title"><a href="{{ '/ar/beyond-the-peaks/' | relative_url }}">ما وراء القمم الشهيرة</a></h3>
      <p class="card__excerpt">نستكشف بمنهجية مناطق تسلق الجبال بالزلاجات في ست قارات، من الوجهات الجبلية الشهيرة إلى مناطق ناشئة أو نائية أو أقل شهرة.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/beyond-the-peaks/' | relative_url }}">استكشف المناطق &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">سلامة تستند إلى الأدلة</p>
      <h3 class="card__title"><a href="{{ '/ar/safety/' | relative_url }}">السلامة الجبلية</a></h3>
      <p class="card__excerpt">كيف تميّز تضاريس الانهيارات الثلجية، وتفهم طبقات الغطاء الثلجي والمقياس الأوروبي لخطر الانهيارات (EAWS)، مع أسس التنقل على الأنهار الجليدية وإنقاذ الرفاق واتخاذ قرارات منظمة أمام المخاطر.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/safety/' | relative_url }}">السلامة الجبلية &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">التعليم والمعدات</p>
      <h3 class="card__title"><a href="{{ '/ar/learn/' | relative_url }}">مركز التعلّم والمعدات</a></h3>
      <p class="card__excerpt">تعلّم خطوة خطوة، من أول صعود بجلود التسلق وانعطاف الركلة (kick turn) إلى التحويل بين الصعود والنزول في الجبال، مع معلومات موضوعية عن معدات التجوال.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/learn/' | relative_url }}">التعلّم</a><a href="{{ '/ar/equipment/' | relative_url }}">المعدات &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">مرجع جغرافي</p>
      <h3 class="card__title"><a href="{{ '/ar/map/' | relative_url }}">الخريطة العالمية وقاعدة بيانات المسارات</a></h3>
      <p class="card__excerpt">خريطة تفاعلية بإحداثيات متحقَّق منها (WGS84) يمكنك تصفية مواقعها حسب التصنيف، ومعها معلومات تاريخية عن المسارات، لا تقارير آنية عن الثلج.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/map/' | relative_url }}">الخريطة العالمية</a><a href="{{ '/ar/routes/' | relative_url }}">المسارات &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">العلوم والأداء</p>
      <h3 class="card__title"><a href="{{ '/ar/research/' | relative_url }}">العلوم والتدريب</a></h3>
      <p class="card__excerpt">كيف تتحوّل بلورات الثلج بعد تساقطها ويُرصد الغلاف الجليدي للأرض، وكيف يتحمّل الجسم الجهد الهوائي الطويل ويتحرك صعودًا، وعلى أي مبادئ يقوم التدريب المنظم.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/research/' | relative_url }}">الأبحاث</a><a href="{{ '/ar/training/' | relative_url }}">التدريب &rarr;</a></div>
    </div>
  </article>

  <article class="card">
    <div class="card__body">
      <p class="eyebrow">مراجع ومنافسات</p>
      <h3 class="card__title"><a href="{{ '/ar/competitions/' | relative_url }}">المنافسات ومسرد المصطلحات</a></h3>
      <p class="card__excerpt">صيغ سباقات الاتحاد الدولي (ISMF)، وأول ظهور أولمبي للرياضة في ميلانو كورتينا 2026، ومصطلحات تقنية بمقابلاتها الإنجليزية والألمانية والفرنسية.</p>
      <div class="card__footer"><a data-cta href="{{ '/ar/competitions/' | relative_url }}">المنافسات</a><a href="{{ '/ar/glossary/' | relative_url }}">مسرد المصطلحات &rarr;</a></div>
    </div>
  </article>
  </div>
</section>
