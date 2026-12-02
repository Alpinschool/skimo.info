# SKI-MO

International website for ski mountaineering and ski touring in Iran. The public address this project is built for is [https://ski-mo.info](https://ski-mo.info).

The site introduces four mountain areas — Damavand, Alam Kuh, Zard Kuh, and the Dena crest — and asks interested visitors to send an expedition inquiry. It is not a ski resort, a shop, or a booking engine. Prices, departure dates, guide names, and company registration are omitted until they are real. Where published elevations disagree, the page says so.

English is the default language (`/`). German is the second language (`/de/`). French and Dutch are reserved in `_data/languages.yml` and are not published.

This repository was started from the same Jekyll structure as `Sport-Climbing/skibergsteigen.ir`, rebranded for the `ski-mo.info` domain.

## Technology

- [Jekyll](https://jekyllrb.com/), built with the [`github-pages`](https://github.com/github/pages-gem) gem so the plugin set matches GitHub Pages
- Liquid, HTML, CSS, and a small vanilla JavaScript file
- Plugins: `jekyll-seo-tag`, `jekyll-sitemap` (both allowed on GitHub Pages)
- No React, Vue, or theme gem. The layouts in `_layouts/` are the theme

## Install and run locally

Requirements: Ruby 3.2 and Bundler.

```bash
bundle config set --local path 'vendor/bundle'
bundle install
bundle exec jekyll serve
```

The site is served at `http://127.0.0.1:4000/`.

Build the static files without starting a server:

```bash
bundle exec jekyll build
```

Output is written to `_site/`, which is gitignored.

## Deploy on GitHub Pages

This repository can be published by GitHub Pages from the default branch, because it uses only supported plugins and does not set a `baseurl`.

1. In the repository settings, under Pages, publish the branch `main`, folder `/` (root).
2. The file `CNAME` contains `ski-mo.info`. In the DNS for that domain, add the records GitHub Pages asks for (an `A`/`AAAA` set or a `CNAME` to the `*.github.io` host). HTTPS is turned on in the Pages settings after DNS resolves.
3. Confirm `https://ski-mo.info/` and `https://ski-mo.info/de/` both respond, and that `https://ski-mo.info/sitemap.xml` lists both languages.

**Custom domain.** `CNAME` is `ski-mo.info`.

## Inquiry form

Delivery is set in `_config.yml`:

```yaml
inquiry:
  endpoint: "https://formsubmit.co/ajax/me@kavehrs.com"
  provider: formsubmit
```

The address is also the published contact email in `_data/site.yml`. Change both together if the mailbox changes.

## Directory structure

```
_config.yml                 site URL, collections, inquiry endpoint
_data/                      navigation, translations, UI strings, photographs
_layouts/                   default, home, page, destination, expedition, journal, article
_includes/                  header, footer, form, cards, gallery, SEO helpers
_destinations/              one file per language per mountain
_expeditions/               outlines, not confirmed departures
_posts/                     journal essays
assets/css, assets/js
assets/images/              photographs, mark, placeholders
assets/fonts/               self-hosted Newsreader and Source Sans 3 (OFL)
de/                         German pages that are not collection documents
index.md and the other root Markdown files   English pages
```
