---
layout: page
lang: fr
section: community
translation_id: community
title: Communauté, contributions & architecture d'évolution
eyebrow: Écosystème éditorial ouvert & ressources pédagogiques
lede: Comment les pratiquants, chercheurs et professionnels de la montagne contribuent à SKIMO — avec notre architecture transparente pour les futurs annuaires, cours et fiches imprimables.
permalink: /fr/community/
description: Voies de contribution à SKIMO, liste de contrôle imprimable avant sortie et architecture évolutive pour les guides certifiés, clubs, entretiens d'experts, fabricants et parcours pédagogiques.
---

<p>SKIMO repose sur une architecture statique durable fondée sur des standards ouverts. Plutôt que de simuler des comptes utilisateurs, des réservations ou des annuaires non vérifiés, chaque module d'extension suit des schémas de métadonnées documentés, une relecture éditoriale et une vérification rigoureuse des sources.</p>

{% capture checklist_fr %}
<div class="grid grid--2">
  <div class="card">
    <div class="card__body">
      <h3>Préparation avant sortie &amp; BERA</h3>
      <ul>
        <li>Bulletin d'estimation du risque d'avalanche (BERA) consulté (indice de risque, situations typiques, orientations et altitudes critiques).</li>
        <li>Météo montagne vérifiée (vent, isotherme 0 &deg;C, précipitations, visibilité).</li>
        <li>Carte topographique (papier + hors-ligne) et itinéraire de repli moins raide préparés.</li>
        <li>Numéros de secours, gardiennage des refuges et horaire de demi-tour validés par tout le groupe.</li>
      </ul>
    </div>
  </div>
  <div class="card">
    <div class="card__body">
      <h3>Contrôle DVA &amp; matériel au départ</h3>
      <ul>
        <li>DVA 457 kHz 3 antennes : batterie &ge; 60 %, test d'émission et de réception effectué en groupe.</li>
        <li>Pelle métallique et sonde (&ge; 240 cm) rangées dans le compartiment sécurité dédié.</li>
        <li>Peaux de phoque, couteaux, mécanisme marche/ski des chaussures et fixations à inserts vérifiés.</li>
        <li>Complément glacier / haute montagne si requis : baudrier, corde, piolet, crampons, kit de secours en crevasse, couverture de survie et trousse de secours.</li>
      </ul>
    </div>
  </div>
</div>
{% endcapture %}

{% include views/community-hub.html checklist_html=checklist_fr %}

<hr>

<h2>Proposer une contribution éditoriale</h2>

<p>Nous accueillons les récits de sortie factuels, les traces GPX WGS84 vérifiées sous licence libre, les enrichissements du glossaire trilingue et les photographies alpines sous licence ouverte. Soumettez vos propositions par Pull Request GitHub ou via notre <a href="{{ '/fr/contact/' | relative_url }}">page Contact</a>.</p>
