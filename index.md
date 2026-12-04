---
layout: landing
lang: en
title: SKIMO
seo_title: "SKIMO — Ski Mountaineering Platform (EN / DE / FR)"
permalink: /
last_modified_at: 2026-12-04
hero_image: alpine-skimo-hero
hero_title: Discover the World of Ski Mountaineering
hero_lede: >-
  Explore iconic alpine destinations, hidden mountain regions across six
  continents, verified routes, equipment, avalanche safety, alpine science, and
  independent journals in English, German, and French.
description: >-
  SKIMO (skimo.info) is an independent ski mountaineering platform with
  trilingual knowledge, destinations, safety, and journals in EN, DE, and FR.
---
{% assign en_dests = site.destinations | where: "lang", "en" | sort: "order" %}
{% assign en_routes = site.routes | where: "lang", "en" %}
{% assign classifications = site.data.discovery.classifications %}
{% assign showcase_ids = "dest-chamonix-mont-blanc,dest-svaneti-caucasus,dest-terskey-ala-too,dest-selkirk-rogers-pass,dest-high-atlas-toubkal,dest-hokkaido-daisetsuzan" | split: "," %}

<section class="section" aria-labelledby="root-destinations-heading">
  <div class="wrap">
    <div class="section-head">
      <div>
        <p class="eyebrow">Discover Beyond the Famous Peaks &middot; Six Continents</p>
        <h2 id="root-destinations-heading" style="margin-top:0;margin-bottom:0.35rem;">Global Ski Mountaineering Destinations</h2>
        <p style="max-width:66ch;color:var(--ink-soft);margin:0;">Structured geographic profiles connecting benchmark alpine massifs with emerging, lesser-known, and remote mountain ranges worldwide.</p>
      </div>
      <div class="section-head__actions">
        <a class="btn btn--primary" href="{{ '/en/beyond-the-peaks/' | relative_url }}">Beyond the Famous Peaks &rarr;</a>
        <a class="btn btn--outline" href="{{ '/en/destinations/' | relative_url }}">All Destinations ({{ en_dests.size }})</a>
      </div>
    </div>

    <div class="grid grid--3">
      {% for tid in showcase_ids %}
        {% assign dest = en_dests | where: "translation_id", tid | first %}
        {% if dest %}
          {% assign d_img = dest.card_image | default: dest.hero_image_id %}
          {% assign cls_obj = classifications | where: "id", dest.classification | first %}
          <article class="card">
            {% if d_img %}
            <a class="card__media" href="{{ dest.url | relative_url }}" tabindex="-1" aria-hidden="true">
              {% include picture.html id=d_img sizes="(min-width: 960px) 33vw, (min-width: 640px) 50vw, 100vw" %}
            </a>
            {% endif %}
            <div class="card__body">
              <div class="card__meta">
                {% if cls_obj %}<span class="badge {{ cls_obj.badge_style }}">{{ cls_obj.label.en }}</span>{% endif %}
                <span>{{ dest.country }}</span>
              </div>
              <h3 class="card__title"><a href="{{ dest.url | relative_url }}">{{ dest.title }}</a></h3>
              <p class="card__excerpt">{{ dest.summary | truncate: 130 }}</p>
              <div class="card__footer">
                <a href="{{ dest.url | relative_url }}">View profile &rarr;</a>
                {% if dest.latitude and dest.longitude %}
                <a href="{{ '/en/map/?focus=' | append: dest.content_id | relative_url }}" style="font-size:0.82rem;color:var(--muted);">Map</a>
                {% endif %}
              </div>
            </div>
          </article>
        {% endif %}
      {% endfor %}
    </div>
  </div>
</section>

<section class="section section--dark" aria-labelledby="root-map-heading">
  <div class="wrap landing-map-banner">
    <div>
      <p class="eyebrow">Interactive Geographic Reference</p>
      <h2 id="root-map-heading" style="margin-top:0;margin-bottom:0.65rem;">Global Destination &amp; Route Map</h2>
      <p style="max-width:60ch;color:#d6e4ee;margin:0 0 1.25rem;">Filter verified mountain regions and historical route references by continent, 6-tier discovery classification, country, mountain range, and difficulty—powered by OpenStreetMap and OpenTopoMap contours.</p>
      <div class="home-hero__actions">
        <a class="btn btn--accent" href="{{ '/en/map/' | relative_url }}">Open Global Map (EN) &rarr;</a>
        <a class="btn btn--ghost-light" href="{{ '/de/map/' | relative_url }}">Weltkarte (DE)</a>
        <a class="btn btn--ghost-light" href="{{ '/fr/map/' | relative_url }}">Carte mondiale (FR)</a>
      </div>
    </div>
    <div class="landing-stats-grid" aria-label="Platform Coverage">
      <div class="landing-stat">
        <span class="landing-stat__num tabular">{{ en_dests.size }}</span>
        <span class="landing-stat__label">Documented Mountain Regions</span>
      </div>
      <div class="landing-stat">
        <span class="landing-stat__num tabular">6</span>
        <span class="landing-stat__label">Continents Covered</span>
      </div>
      <div class="landing-stat">
        <span class="landing-stat__num tabular">{{ en_routes.size }}</span>
        <span class="landing-stat__label">Verified Route References</span>
      </div>
      <div class="landing-stat">
        <span class="landing-stat__num tabular">3</span>
        <span class="landing-stat__label">Independent Editions (EN · DE · FR)</span>
      </div>
    </div>
  </div>
</section>

<section class="section section--alt" aria-labelledby="root-pillars-heading">
  <div class="wrap">
    <p class="eyebrow">Information Architecture</p>
    <h2 id="root-pillars-heading" style="margin-top:0;margin-bottom:1.25rem;">Knowledge, Safety &amp; The Wider Alpine World</h2>

    <div class="grid grid--4">
      <article class="card">
        <div class="card__body">
          <p class="eyebrow">Safety &amp; Science</p>
          <h3 class="card__title"><a href="{{ '/en/safety/' | relative_url }}">Avalanche &amp; Glacier Safety</a></h3>
          <p class="card__excerpt">Snowpack stratification, EAWS danger scales, terrain traps, companion rescue, and alpine physiology.</p>
          <div class="card__footer"><a href="{{ '/en/safety/' | relative_url }}">Safety Hub &rarr;</a></div>
        </div>
      </article>

      <article class="card">
        <div class="card__body">
          <p class="eyebrow">Education &amp; Gear</p>
          <h3 class="card__title"><a href="{{ '/en/learn/' | relative_url }}">Learning Center &amp; Equipment</a></h3>
          <p class="card__excerpt">Structured progression from first skin track to alpine transitions alongside objective touring hardware references.</p>
          <div class="card__footer"><a href="{{ '/en/equipment/' | relative_url }}">Equipment &rarr;</a></div>
        </div>
      </article>

      <article class="card">
        <div class="card__body">
          <p class="eyebrow">Wider Alpine World</p>
          <h3 class="card__title"><a href="{{ '/en/where-disciplines-meet/' | relative_url }}">Where Disciplines Meet</a></h3>
          <p class="card__excerpt">How ski mountaineering connects with high-altitude alpinism, glacier travel, ice, mixed climbing, and winter mountaineering.</p>
          <div class="card__footer"><a href="{{ '/en/alpine-world/' | relative_url }}">Alpine World &rarr;</a></div>
        </div>
      </article>

      <article class="card">
        <div class="card__body">
          <p class="eyebrow">Independent Journals</p>
          <h3 class="card__title"><a href="{{ '/en/blog/' | relative_url }}">Trilingual Editorial Blogs</a></h3>
          <p class="card__excerpt">Independent long-form articles written natively in English, German, and French—never machine-translated duplicates.</p>
          <div class="card__footer">
            <a href="{{ '/en/blog/' | relative_url }}">EN</a>
            <a href="{{ '/de/blog/' | relative_url }}">DE</a>
            <a href="{{ '/fr/blog/' | relative_url }}">FR &rarr;</a>
          </div>
        </div>
      </article>
    </div>

    <div class="callout callout--safety" style="margin-top: 2rem; margin-bottom: 0;">
      <p class="callout__title">Editorial Independence &amp; Mountain Safety</p>
      <p>SKIMO is an independent international digital reference platform and is not officially affiliated with the ISMF or any national federation. Online articles never substitute for certified mountain training, companion-rescue practice, or current local avalanche forecasts.</p>
    </div>
  </div>
</section>
