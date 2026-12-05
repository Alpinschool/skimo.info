---
layout: page
lang: fr
section: about
translation_id: privacy
title: Confidentialité & Politique cookies
eyebrow: Préparation RGPD & Minimisation des données
lede: Comment SKIMO traite la confidentialité des visiteurs, la mesure d'audience sans cookies, les préférences locales du navigateur et l'hébergement statique.
permalink: /fr/privacy/
last_modified_at: 2026-12-04
description: "Politique de confidentialité de SKIMO : zéro cookie de suivi, Cloudflare Web Analytics sans cookies, thème local, droits RGPD et hébergement."
---

## Principe de minimisation des données

SKIMO (`https://skimo.info`) est un site statique conçu pour fonctionner sans comptes utilisateurs, sans cookies publicitaires et sans traceurs comportementaux inter-sites.

## Cookies &amp; stockage local

- **Aucun cookie publicitaire, marketing ou analytique** : SKIMO ne dépose aucun cookie de suivi et ne charge aucun réseau publicitaire ou traceur social tiers.
- **Préférence de thème (`localStorage`)** : si vous basculez entre le mode clair et le mode sombre, votre navigateur enregistre uniquement la préférence fonctionnelle `skimo-theme` localement sur votre appareil ; elle n'est transmise à aucun serveur.

## Mesure d'audience sans cookies (Cloudflare Web Analytics)

Pour mesurer de manière agrégée la fréquentation, les sites référents et les performances réelles de chargement (Core Web Vitals : LCP, INP, CLS), SKIMO utilise **Cloudflare Web Analytics**, un outil de mesure respectueux de la vie privée et sans cookies diffusé via l'infrastructure edge de Cloudflare (`static.cloudflareinsights.com`).

- **Sans cookies, sans `localStorage`, sans empreinte numérique** : Cloudflare Web Analytics ne stocke aucun identifiant sur votre terminal, ne vous suit pas d'un site à l'autre et n'établit aucun profil personnel.
- **Statistiques agrégées uniquement** : seules des données non personnelles et agrégées (URL consultée, domaine référent, pays, catégorie d'appareil/navigateur et temps de chargement) sont traitées.
- **Alternatives sans cookies &amp; limite de consentement** : toute autre solution prise en charge par la configuration de la plateforme (comme Plausible ou Umami) respecte le même cadre strict sans cookies ni profilage. Si un outil utilisant des cookies ou traitant des données personnelles devait un jour être envisagé, cette politique serait mise à jour au préalable et un consentement explicite serait mis en place avant toute activation.

## Formulaires de contact &amp; lettre d'information

En l'absence de serveur de traitement actif au lancement, aucun formulaire de ce site ne collecte, ne stocke ni ne transmet de données personnelles — et aucune adresse d'abonné n'est jamais enregistrée dans les fichiers statiques du dépôt ou le stockage du navigateur. Lorsqu'un prestataire d'envoi externe (par ex. Listmonk, MailerLite, Buttondown ou Brevo) est configuré dans `_config.yml`, les inscriptions s'effectuent par segment linguistique (`en`, `de`, `fr`) avec double opt-in obligatoire, préférences thématiques facultatives et désinscription en un clic. Les courriels envoyés directement à la rédaction sont utilisés exclusivement pour répondre à votre demande ou corriger un contenu.

## Tuiles cartographiques (OpenStreetMap &amp; OpenTopoMap)

Sur la [Carte interactive]({{ '/fr/map/' | relative_url }}) ainsi que sur les fiches de destinations et d'itinéraires, le moteur Leaflet hébergé localement charge des tuiles cartographiques auprès d'OpenStreetMap (`tile.openstreetmap.org`) ou d'OpenTopoMap (`opentopomap.org`). Comme pour toute requête d'image externe, votre navigateur transmet des données techniques standard (adresse IP, agent utilisateur) au serveur de tuiles selon sa propre politique de confidentialité. Aucun script externe CDN ni cookie de suivi n'est chargé par SKIMO.

## Hébergement statique, CDN &amp; journaux techniques

Le site est hébergé sur **GitHub Pages** et diffusé via **Cloudflare** (DNS, chiffrement TLS/HTTPS, protection DDoS et mise en cache edge). Comme toute infrastructure web standard, GitHub et Cloudflare peuvent traiter temporairement des métadonnées techniques de connexion (adresse IP, ressource demandée, en-têtes HTTP standard) strictement pour la sécurité, la prévention des abus et la fiabilité du service, selon leurs politiques de confidentialité respectives.

## Contenus tiers &amp; droits RGPD

Nous évitons les intégrations tierces (iframes) par défaut. Si vous nous transmettez volontairement des données personnelles (par exemple par courriel), vous disposez des droits d'accès, de rectification et d'effacement prévus par le RGPD en nous écrivant via la [page Contact]({{ '/fr/contact/' | relative_url }}).
