---
layout: page
lang: en
section: newsletter
title: SKIMO Newsletter & Federation News
seo_title: "SKIMO Newsletter & Federation News (EN / DE / FR)"
eyebrow: Shared Dispatch Hub · Federation Feeds · Double Opt-In · GDPR
lede: >-
  One shared SKIMO newsletter hub for English, German, and French editorial
  editions—plus live public headlines from international alpine federations.
permalink: /newsletter/
redirect_from:
  - /en/newsletter/
  - /de/newsletter/
  - /fr/newsletter/
last_modified_at: 2026-12-04
description: >-
  Shared SKIMO newsletter hub with EN/DE/FR edition signup, GDPR double opt-in,
  and public federation news feeds for ski mountaineering and related alpine sports.
---

{% include federation-news.html %}

<hr>

<h2>Subscribe to a Language Edition</h2>
<p>Choose the editorial language you want to receive. Each edition is an independent subscriber segment—signing up for one language does not subscribe you to the others.</p>

<div class="grid grid--3 newsletter-edition-grid">
  {% include newsletter-form.html id_prefix="nl-en" compact=true force_lang="en" %}
  {% include newsletter-form.html id_prefix="nl-de" compact=true force_lang="de" %}
  {% include newsletter-form.html id_prefix="nl-fr" compact=true force_lang="fr" %}
</div>
