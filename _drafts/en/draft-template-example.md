---
content_id: post-en-draft-template-example
lang: en
content_type: article
status: draft
title: "Draft Template: Seasonal Glacier Transition Checklist"
subtitle: Editorial working draft demonstrating SKIMO's Git-based draft and peer-review workflow.
description: Example draft stored in _drafts/en/ — excluded from production builds until reviewed and promoted to _posts/en/.
date: 2026-11-15
last_modified_at: 2026-11-15
author: skimo-editorial
reviewer: safety-review-desk
category: safety
tags:
  - glacier-travel
  - planning
  - draft-example
featured: false
editor_pick: false
direct_answer: "This file is an unpublished editorial template inside _drafts/en/. Jekyll excludes _drafts/ from production builds automatically and renders them only during local preview with --drafts."
references:
  - title: "UIAA Mountain Medicine & Safety Standards"
    url: "https://www.theuiaa.org/"
    note: "Reference framework for alpine safety review."
---

## Editorial Draft Notes

Use `_drafts/en/`, `_drafts/de/`, or `_drafts/fr/` for work-in-progress articles that should not publish to `https://skimo.info` yet.

1. Preview locally with `bundle exec jekyll serve --drafts --future --config _config.yml,_config_dev.yml`.
2. Open a Pull Request on GitHub using the Editorial Review checklist.
3. Once approved, set `status: published`, assign the target publication date (`YYYY-MM-DD`), and move the file into `_posts/<lang>/YYYY-MM-DD-slug.md`.
