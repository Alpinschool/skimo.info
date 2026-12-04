---
layout: page
lang: en
section: newsletter
title: SKIMO Newsletter Subscription (Draft)
seo_title: "SKIMO Newsletter Subscription — Draft"
eyebrow: Draft · Not Published · Double Opt-In · GDPR
lede: >-
  Draft subscription interface for independent English, German, and French
  SKIMO editorial editions. Kept unpublished until an external mailing provider
  is connected.
permalink: /newsletter/subscribe/
last_modified_at: 2026-12-04
status: draft
noindex: true
description: >-
  Unpublished draft of the SKIMO EN/DE/FR newsletter subscription forms with
  topic preferences, mandatory double opt-in, and GDPR consent.
---

<div class="callout callout--safety">
  <p class="callout__title">Draft — Not Public</p>
  <p>This subscription page is intentionally unpublished. The public federation news hub lives at <a href="{{ '/feed/' | relative_url }}">/feed/</a>. Reactivate these forms only after a mailing provider endpoint is configured in <code>_config.yml</code>.</p>
</div>

<h2>Subscribe to a Language Edition</h2>
<p>Choose the editorial language you want to receive. Each edition is an independent subscriber segment—signing up for one language does not subscribe you to the others.</p>

<div class="grid grid--3 newsletter-edition-grid">
  {% include newsletter-form.html id_prefix="nl-en" compact=true force_lang="en" %}
  {% include newsletter-form.html id_prefix="nl-de" compact=true force_lang="de" %}
  {% include newsletter-form.html id_prefix="nl-fr" compact=true force_lang="fr" %}
</div>
