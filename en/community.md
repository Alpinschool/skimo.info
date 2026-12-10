---
layout: page
lang: en
section: community
translation_id: community
title: Community, Contributions & Platform Expansion
eyebrow: Open Editorial Ecosystem & Educational Resources
lede: How ski mountaineers, researchers, and mountain professionals contribute to SKIMO—plus our transparent architecture for future directories, courses, and printable field resources.
permalink: /community/
description: "SKIMO community contribution pathways, printable pre-tour safety checklist, and roadmap for verified guides, clubs, interviews, manufacturers, and courses."
hero_image_id: storebjorn-transition
redirect_from:
  - /en/community/
---

<p>SKIMO is engineered as a durable, static, open-standards knowledge platform. Rather than deploying unverified user accounts, booking gateways, or fabricated directories, every contribution and expansion module follows documented metadata schemas, editorial peer review, and strict factual verification.</p>

{% capture checklist_en %}
<div class="grid grid--2">
  <div class="card">
    <div class="card__body">
      <h3>Pre-Tour Planning &amp; Avalanche Check</h3>
      <ul>
        <li>Official regional avalanche bulletin reviewed (danger level, avalanche problems, critical aspects &amp; elevations).</li>
        <li>Mountain weather forecast checked (wind speed/direction, freezing level, precipitation, visibility).</li>
        <li>Topographic map (paper + offline digital) and alternative low-angle retreat line prepared.</li>
        <li>Emergency numbers, hut staffing, and turnaround time agreed by every group member.</li>
      </ul>
    </div>
  </div>
  <div class="card">
    <div class="card__body">
      <h3>Trailhead Companion-Rescue &amp; Hardware Check</h3>
      <ul>
        <li>457 kHz digital 3-antenna transceiver: battery &ge; 60%, group send/receive check verified.</li>
        <li>Metal avalanche shovel and probe (&ge; 240 cm) packed in dedicated accessible compartment.</li>
        <li>Climbing skins, ski crampons, boot walk/ski mechanism, and binding release inspected.</li>
        <li>Glacier / alpine objective additions (when required): harness, rope, ice axe, boot crampons, crevasse-rescue kit, bivy &amp; first aid.</li>
      </ul>
    </div>
  </div>
</div>
{% endcapture %}

{% include views/community-hub.html checklist_html=checklist_en %}

<hr>

<h2>How to Submit Editorial Contributions</h2>

<p>We welcome factual field trip reports, verified WGS84 GPX tracks with open-license provenance, multilingual glossary refinements, and openly licensed mountain photography. Submit via GitHub Pull Request following our Editorial Workflow or write via our <a href="{{ '/contact/' | relative_url }}">Contact page</a>.</p>
