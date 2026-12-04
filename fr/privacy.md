---
layout: page
lang: fr
section: about
translation_id: privacy
title: Confidentialité & Politique cookies
eyebrow: Préparation RGPD & Minimisation des données
lede: Comment SKIMO traite la confidentialité des visiteurs, les préférences locales du navigateur, l'hébergement statique et les services externes sans pistage publicitaire.
permalink: /fr/privacy/
description: "Politique de confidentialité et cookies de SKIMO : zéro traceur publicitaire, préférence de thème locale, RGPD et hébergement statique."
---

## Principe de minimisation des données

SKIMO (`https://skimo.info`) est un site statique conçu pour fonctionner sans collecte de données personnelles, sans cookies publicitaires et sans traceurs comportementaux tiers.

## Cookies &amp; stockage local

- **Aucun cookie publicitaire ou analytique** : par défaut, SKIMO ne dépose aucun cookie de suivi et ne charge aucun réseau publicitaire tiers.
- **Préférence de thème (`localStorage`)** : si vous basculez entre le mode clair et le mode sombre, votre navigateur enregistre uniquement la préférence fonctionnelle `skimo-theme` localement sur votre appareil ; elle n'est transmise à aucun serveur.
- **Évolutions futures éventuelles** : si un outil de mesure d'audience respectueux de la vie privée ou une lettre d'information externe est activé ultérieurement, cette page sera mise à jour au préalable et les mécanismes de consentement requis par le RGPD seront mis en place.

## Formulaires de contact &amp; lettre d'information

En l'absence de serveur de traitement actif au lancement, aucun formulaire de ce site ne collecte, ne stocke ni ne transmet de données personnelles — et aucune adresse d'abonné n'est jamais enregistrée dans les fichiers statiques du dépôt ou le stockage du navigateur. Lorsqu'un prestataire d'envoi externe (par ex. Listmonk, MailerLite, Buttondown ou Brevo) est configuré dans `_config.yml`, les inscriptions s'effectuent par segment linguistique (`en`, `de`, `fr`) avec double opt-in obligatoire, préférences thématiques facultatives et désinscription en un clic. Les courriels envoyés directement à la rédaction sont utilisés exclusivement pour répondre à votre demande ou corriger un contenu.

## Tuiles cartographiques (OpenStreetMap &amp; OpenTopoMap)

Sur la [Carte interactive]({{ '/fr/map/' | relative_url }}) ainsi que sur les fiches de destinations et d'itinéraires, le moteur Leaflet hébergé localement charge des tuiles cartographiques auprès d'OpenStreetMap (`tile.openstreetmap.org`) ou d'OpenTopoMap (`opentopomap.org`). Comme pour toute requête d'image externe, votre navigateur transmet des données techniques standard (adresse IP, agent utilisateur) au serveur de tuiles selon sa propre politique de confidentialité. Aucun script externe CDN ni cookie de suivi n'est chargé par SKIMO.

## Hébergement statique &amp; journaux techniques

Le site est hébergé sur GitHub Pages. Comme toute infrastructure web standard, l'hébergeur peut traiter temporairement des données techniques de connexion (adresse IP, ressource demandée) pour la sécurité et la fiabilité du service, selon sa propre politique de confidentialité.

## Contenus tiers &amp; droits RGPD

Nous évitons les intégrations tierces (iframes) par défaut. Si vous nous transmettez volontairement des données personnelles (par exemple par courriel), vous disposez des droits d'accès, de rectification et d'effacement prévus par le RGPD en nous écrivant via la [page Contact]({{ '/fr/contact/' | relative_url }}).
