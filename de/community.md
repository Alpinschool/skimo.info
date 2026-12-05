---
layout: page
lang: de
section: community
translation_id: community
title: Community, Mitwirkung & Ausbauarchitektur
eyebrow: Offenes Redaktionsökosystem & Lernressourcen
lede: Wie Skibergsteiger, Forschende und Bergprofis zu SKIMO beitragen können — samt transparenter Architektur für künftige Verzeichnisse, Kurse und druckbare Checklisten.
permalink: /de/community/
description: "Mitwirkung bei SKIMO, druckbare Tourenplanungs-Checkliste sowie Ausbauarchitektur für Bergführer, Alpenvereine, Interviews, Herstellerprofile und Kurse."
hero_image_id: storebjorn-transition
---

<p>SKIMO ist als langlebige, statische Fachplattform auf offenen Standards konzipiert. Statt ungeprüfter Benutzerkonten, Buchungssysteme oder erfundener Verzeichnisse folgt jedes Erweiterungsmodul dokumentierten Metadatenschemata, redaktioneller Fachprüfung und klarer Quellenprüfung.</p>

{% capture checklist_de %}
<div class="grid grid--2">
  <div class="card">
    <div class="card__body">
      <h3>Tourenplanung &amp; Lawinenlagebericht</h3>
      <ul>
        <li>Amtlichen regionalen Lawinenlagebericht geprüft (Gefahrenstufe, Lawinenprobleme, kritische Expositionen &amp; Höhenlagen).</li>
        <li>Bergwetterbericht geprüft (Windstärke/-richtung, Nullgradgrenze, Niederschlag, Sichtverhältnisse).</li>
        <li>Topografische Karte (Papier + Offline-Digitalkarte) sowie flachere Ausweichroute vorbereitet.</li>
        <li>Notrufnummern, Hüttenstatus und verbindliche Umkehrzeit im gesamten Team abgestimmt.</li>
      </ul>
    </div>
  </div>
  <div class="card">
    <div class="card__body">
      <h3>LVS- &amp; Ausrüstungscheck am Ausgangspunkt</h3>
      <ul>
        <li>457-kHz-3-Antennen-LVS-Gerät: Batteriestand &ge; 60 %, Sende- und Empfangstest in der Gruppe durchgeführt.</li>
        <li>Lawinenschaufel aus Metall und Sonde (&ge; 240 cm) griffbereit im Sicherheitsfach verstaut.</li>
        <li>Steigfelle, Harscheisen, Geh-/Abfahrtsmechanismus der Schuhe sowie Pin-Bindung geprüft.</li>
        <li>Zusatzausrüstung bei Gletscher-/Hochtouren: Gurt, Seil, Pickel, Steigeisen, Spaltenbergungsset, Biwaksack &amp; Erste Hilfe.</li>
      </ul>
    </div>
  </div>
</div>
{% endcapture %}

{% include views/community-hub.html checklist_html=checklist_de %}

<hr>

<h2>Redaktionelle Beiträge einreichen</h2>

<p>Wir begrüßen sachliche Tourenberichte, verifizierte WGS84-GPX-Dateien mit geklärter Lizenz, Erweiterungen für das dreisprachige Glossar sowie frei lizenzierte Gebirgsfotografie. Einreichungen sind per GitHub Pull Request oder über unsere <a href="{{ '/de/contact/' | relative_url }}">Kontaktseite</a> möglich.</p>
