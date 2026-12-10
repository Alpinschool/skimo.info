---
layout: page
lang: en
section: about
translation_id: privacy
title: Privacy & Cookie Policy
eyebrow: GDPR Readiness & Data Minimization
lede: How SKIMO handles visitor privacy, cookieless aggregate analytics, local browser preferences, static hosting, and third-party services without intrusive tracking.
permalink: /privacy/
last_modified_at: 2026-12-04
description: "SKIMO privacy and cookie policy: zero tracking cookies, cookieless Cloudflare Web Analytics, local theme storage, GDPR rights, and hosting disclosures."
redirect_from:
  - /privacy-policy/
  - /en/privacy/
---

## Data Minimization Principle

SKIMO (`https://skimo.info`) is published as a static website designed to operate without visitor accounts, advertising cookies, or cross-site behavioral trackers.

## Cookies &amp; Local Storage

- **No Advertising, Marketing, or Analytics Cookies**: SKIMO sets no tracking cookies and loads no third-party advertising networks or social-tracking scripts.
- **Theme Preference (`localStorage`)**: If you toggle between light and dark display modes, your browser stores a single functional preference (`skimo-theme`) locally on your device. This value is never transmitted to any server.

## Cookieless Web Analytics (Cloudflare Web Analytics)

To understand aggregate readership, referring sources, and real-world page performance (Core Web Vitals: LCP, INP, CLS), SKIMO uses **Cloudflare Web Analytics**, a privacy-first, cookieless measurement service delivered via Cloudflare's edge infrastructure (`static.cloudflareinsights.com`).

- **No cookies, no `localStorage`, no fingerprinting**: Cloudflare Web Analytics does not store identifiers on your device, does not track you across websites, and does not build personal profiles.
- **Aggregate metrics only**: Only non-personal, aggregated measurements (such as page URL, HTTP referrer, country, device/browser category, and page-load timings) are processed.
- **Optional cookieless alternatives &amp; consent boundary**: Any alternative analytics provider supported by the platform configuration (such as Plausible or Umami) is restricted to the same strictly cookieless, non-profiling standard. Should any cookie-based or personal-data-processing analytics ever be considered in the future, this policy will be updated beforehand and explicit opt-in consent will be implemented prior to activation.

## Contact &amp; Newsletter Forms

Because SKIMO is statically hosted without an active form-processing backend at launch, no form on this site silently collects, stores, or transmits personal data—and subscriber addresses are never saved in static repository files or browser storage. When an external email marketing provider (such as Listmonk, MailerLite, Buttondown, or Brevo) is connected in `_config.yml`, subscriptions operate per language segment (`en`, `de`, `fr`) with mandatory double opt-in, optional topic preferences, and one-click unsubscribe. Correspondence sent directly via email is processed solely to respond to your inquiry or editorial correction.

## Interactive Map Tiles (OpenStreetMap &amp; OpenTopoMap)

On the [Interactive Map]({{ '/map/' | relative_url }}) and individual Destination and Route detail pages, the locally hosted Leaflet mapping engine requests map tile images from OpenStreetMap (`tile.openstreetmap.org`) or OpenTopoMap (`opentopomap.org`). As with any external image request, your browser transmits standard technical request headers (including IP address and User-Agent) to the tile server under OpenStreetMap Foundation and OpenTopoMap privacy policies. No map library scripts are loaded from third-party CDNs, and no tracking cookies are set by SKIMO.

## Static Hosting, CDN &amp; Server Logs

This site is hosted on **GitHub Pages** and delivered through **Cloudflare** (DNS, TLS/HTTPS encryption, DDoS protection, and edge caching). Like standard web infrastructure, GitHub and Cloudflare may process transient technical connection metadata (such as IP address, requested path, and standard HTTP headers) strictly for security, abuse prevention, and delivery reliability under their respective privacy policies.

## Third-Party Embeds &amp; External Links

We avoid loading third-party iframes or embeds by default so external providers cannot track visitors passively. Clicking an external reference link (such as Wikimedia Commons, institutional avalanche services, or KavehRS.com) takes you to an external website governed by its own privacy policy.

## Image Licensing &amp; Attribution

All published photographs are openly licensed with full attribution documented on our [Photo Credits]({{ '/photo-credits/' | relative_url }}) page.

## Your Rights (GDPR)

Where personal data is voluntarily shared with us (for example, via email), you have the right to request access, rectification, or erasure under applicable data protection laws by contacting us via our [Contact page]({{ '/contact/' | relative_url }}).
