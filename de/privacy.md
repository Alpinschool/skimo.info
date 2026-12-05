---
layout: page
lang: de
section: about
translation_id: privacy
title: Datenschutz & Cookie-Richtlinie
eyebrow: DSGVO-Bereitschaft & Datensparsamkeit
lede: Wie SKIMO mit Besucherdaten, cookieloser Reichweitenmessung, lokalen Browser-Einstellungen, statischem Hosting und externen Diensten umgeht.
permalink: /de/privacy/
last_modified_at: 2026-12-04
description: "Datenschutz- und Cookie-Richtlinie von SKIMO: keine Tracking-Cookies, cookielose Cloudflare Web Analytics, lokales Theme, DSGVO und Hosting."
---

## Grundsatz der Datensparsamkeit

SKIMO (`https://skimo.info`) wird als statische Website betrieben — ohne Nutzerkonten, ohne Werbe-Cookies und ohne websiteübergreifendes Verhaltens-Tracking.

## Cookies &amp; lokaler Speicher

- **Keine Werbe-, Marketing- oder Analyse-Cookies**: SKIMO setzt keine Tracking-Cookies und bindet keine Drittanbieter-Werbenetzwerke oder Social-Media-Tracker ein.
- **Darstellungsmodus (`localStorage`)**: Beim Wechsel zwischen hellem und dunklem Modus speichert der Browser lediglich die funktionale Einstellung `skimo-theme` lokal auf dem Endgerät; sie wird an keinen Server übermittelt.

## Cookielose Webanalyse (Cloudflare Web Analytics)

Um aggregierte Seitenaufrufe, verweisende Quellen und reale Ladezeiten (Core Web Vitals: LCP, INP, CLS) auszuwerten, nutzt SKIMO **Cloudflare Web Analytics** — einen datenschutzfreundlichen, vollständig cookielosen Analysedienst über die Edge-Infrastruktur von Cloudflare (`static.cloudflareinsights.com`).

- **Keine Cookies, kein `localStorage`, kein Fingerprinting**: Cloudflare Web Analytics speichert keine Kennungen auf Ihrem Endgerät, verfolgt keine Besucher über andere Websites hinweg und erstellt keine personenbezogenen Profile.
- **Ausschließlich aggregierte Kennzahlen**: Verarbeitet werden nur nicht personenbezogene, aggregierte Daten (z. B. aufgerufene URL, Referrer-Domain, Land, Geräte-/Browserkategorie und Ladezeiten).
- **Optionale cookielose Alternativen &amp; Einwilligungsgrenze**: Auch künftig konfigurierbare datenschutzfreundliche Alternativen (z. B. Plausible oder Umami) folgen demselben strikt cookielosen Standard ohne Profilbildung. Sollten jemals cookiebasierte oder personenbezogene Analyse-Dienste erwogen werden, erfolgen vorab eine Aktualisierung dieser Richtlinie sowie eine ausdrückliche Einwilligungslösung nach DSGVO/TDDDG.

## Kontakt- &amp; Newsletter-Formulare

Da auf dieser statischen Plattform zum Start kein eigenes Formular-Backend betrieben wird, erheben, speichern oder übertragen die Formulare auf dieser Website keine personenbezogenen Daten — und Abonnentendaten werden niemals in statischen Repository-Dateien oder im Browser gespeichert. Sobald ein externer E-Mail-Dienst (z. B. Listmonk, MailerLite, Buttondown oder Brevo) in `_config.yml` angebunden wird, erfolgen Anmeldungen sprachgetrennt (`en`, `de`, `fr`) mit verpflichtendem Double-Opt-in, freiwilliger Themenauswahl und direkter Abmeldemöglichkeit. Direkte E-Mail-Anfragen werden ausschließlich zur Bearbeitung des jeweiligen Anliegens genutzt.

## Interaktive Kartenkacheln (OpenStreetMap &amp; OpenTopoMap)

Auf der [Interaktiven Karte]({{ '/de/map/' | relative_url }}) sowie auf einzelnen Ziel- und Routenprofilen lädt die lokal eingebundene Kartenengine Leaflet Kartenkacheln von OpenStreetMap (`tile.openstreetmap.org`) oder OpenTopoMap (`opentopomap.org`). Dabei übermittelt Ihr Browser technisch notwendige Verbindungsdaten (insbesondere IP-Adresse und User-Agent) an die jeweiligen Kachelserver gemäß deren Datenschutzhinweisen. Es werden keine Drittanbieter-Skript-CDNs eingebunden und keine Tracking-Cookies gesetzt.

## Statisches Hosting, CDN &amp; Serverprotokolle

Die Auslieferung erfolgt über **GitHub Pages** in Verbindung mit **Cloudflare** (DNS, TLS/HTTPS-Verschlüsselung, DDoS-Schutz und Edge-Caching). Dabei verarbeiten GitHub und Cloudflare technisch bedingte Verbindungsdaten (z. B. IP-Adresse, abgerufener Pfad und Standard-HTTP-Header) ausschließlich zur sicheren und zuverlässigen Auslieferung gemäß ihren jeweiligen Datenschutzerklärungen.

## Externe Links &amp; Bildlizenzen

Auf passive Drittanbieter-Einbettungen (Iframes) wird verzichtet. Alle verwendeten Fotos sind offen lizenziert und auf der Seite [Bildnachweise]({{ '/de/photo-credits/' | relative_url }}) dokumentiert.

## Betroffenenrechte (DSGVO)

Sofern Sie uns freiwillig personenbezogene Daten (z. B. per E-Mail) übermitteln, stehen Ihnen die gesetzlichen Rechte auf Auskunft, Berichtigung und Löschung zu. Kontaktmöglichkeiten finden Sie auf der [Kontaktseite]({{ '/de/contact/' | relative_url }}).
