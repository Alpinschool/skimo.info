---
layout: page
lang: en
section: about
translation_id: privacy
title: Privacy & Cookie Policy
eyebrow: GDPR Readiness & Data Minimization
lede: How SKIMO handles visitor privacy, local browser preferences, static hosting logs, and third-party services without intrusive tracking.
permalink: /en/privacy/
redirect_from:
  - /privacy-policy/
description: "SKIMO privacy and cookie policy: zero marketing trackers, local theme storage, GDPR readiness, and transparent static hosting disclosures."
---

## Data Minimization Principle

SKIMO (`https://skimo.info`) is published as a static website designed to operate without collecting personal data, setting advertising cookies, or running third-party behavioral trackers.

## Cookies &amp; Local Storage

- **No Advertising or Analytics Cookies**: By default, SKIMO sets no tracking cookies and loads no third-party advertising networks or social-tracking scripts.
- **Theme Preference (`localStorage`)**: If you toggle between light and dark display modes, your browser stores a single functional preference (`skimo-theme`) locally on your device. This value is never transmitted to any server.
- **Optional Future Analytics**: If privacy-friendly analytics or an external newsletter service is enabled in the future, this policy will be updated prior to activation, and appropriate consent mechanisms will be deployed where required by GDPR/ePrivacy rules.

## Contact &amp; Newsletter Forms

Because SKIMO is statically hosted without an active form-processing backend at launch, no form on this site silently collects, stores, or transmits personal data—and subscriber addresses are never saved in static repository files or browser storage. When an external email marketing provider (such as Listmonk, MailerLite, Buttondown, or Brevo) is connected in `_config.yml`, subscriptions operate per language segment (`en`, `de`, `fr`) with mandatory double opt-in, optional topic preferences, and one-click unsubscribe. Correspondence sent directly via email is processed solely to respond to your inquiry or editorial correction.

## Interactive Map Tiles (OpenStreetMap &amp; OpenTopoMap)

On the [Interactive Map]({{ '/en/map/' | relative_url }}) and individual Destination and Route detail pages, the locally hosted Leaflet mapping engine requests map tile images from OpenStreetMap (`tile.openstreetmap.org`) or OpenTopoMap (`opentopomap.org`). As with any external image request, your browser transmits standard technical request headers (including IP address and User-Agent) to the tile server under OpenStreetMap Foundation and OpenTopoMap privacy policies. No map library scripts are loaded from third-party CDNs, and no tracking cookies are set by SKIMO.

## Static Hosting &amp; Server Logs

This site is served via GitHub Pages. Like standard web hosting infrastructure, the hosting provider may process transient technical connection data (such as IP address and requested path) for security, abuse prevention, and delivery reliability under its own privacy documentation.

## Third-Party Embeds &amp; External Links

We avoid loading third-party iframes or embeds by default so external providers cannot track visitors passively. Clicking an external reference link (such as Wikimedia Commons, institutional avalanche services, or KavehRS.com) takes you to an external website governed by its own privacy policy.

## Image Licensing &amp; Attribution

All published photographs are openly licensed with full attribution documented on our [Photo Credits]({{ '/en/photo-credits/' | relative_url }}) page.

## Your Rights (GDPR)

Where personal data is voluntarily shared with us (for example, via email), you have the right to request access, rectification, or erasure under applicable data protection laws by contacting us via our [Contact page]({{ '/en/contact/' | relative_url }}).
