# Multilingual Newsletter & Audience Engagement Integration

The public federation headline hub lives at `/feed/`. Legacy newsletter URLs (`/newsletter/`, `/en/newsletter/`, `/de/newsletter/`, `/fr/newsletter/`) permanently redirect there.

EN / DE / FR newsletter subscription forms are currently **unpublished drafts** in `_drafts/en/newsletter-subscription.md` and must stay disabled until an external mailing provider endpoint is configured. Do not re-publish subscription UI on contact pages or the public feed hub while the draft remains inactive.

## Privacy & Security Guarantee

- **No static subscriber storage**: Subscriber emails, names, consent logs, and topic preferences are **never** stored in Jekyll files, Git commits, or `localStorage`/`sessionStorage`.
- **No client-side secrets**: API keys, SMTP credentials, or webhook secrets must **never** be placed in `_config.yml` or browser JavaScript. Only public form submission endpoints or serverless proxy URLs belong in `_config.yml`.
- **Double opt-in (DOI) required**: Subscriptions must remain unconfirmed until the subscriber clicks a time-limited verification link sent by the email service provider.
- **GDPR-conscious consent**: Every form requires explicit unchecked opt-in consent linking to the localized Privacy Policy (`/en/privacy/`, `/de/privacy/`, `/fr/privacy/`).

## Configuration Architecture (`_config.yml`)

```yaml
newsletter:
  provider: "mailerlite" # or "listmonk", "buttondown", "brevo", "form-post"
  double_opt_in: true
  unsubscribe_url: "https://mail.skimo.info/subscription/manage"
  manage_preferences_url: "https://mail.skimo.info/subscription/preferences"
  segments:
    en:
      endpoint: "https://your-provider-or-worker.example/subscribe/en"
      list_id: "skimo-en-dispatch"
    de:
      endpoint: "https://your-provider-or-worker.example/subscribe/de"
      list_id: "skimo-de-dispatch"
    fr:
      endpoint: "https://your-provider-or-worker.example/subscribe/fr"
      list_id: "skimo-fr-dispatch"
```

When `endpoint` is empty (the default before external service activation), submitting any newsletter form validates inputs in the user's language and displays an honest, localized notice explaining that the external mailing provider is not yet connected—without transmitting or storing any personal data.

## Submitted Payload Contract

Each form sends standard `multipart/form-data` (or HTML form POST when `provider: "form-post"`):

| Field | Example | Purpose |
| --- | --- | --- |
| `language` | `en` \| `de` \| `fr` | Language segmentation (independent EN/DE/FR audiences). |
| `list_id` | `skimo-de-dispatch` | Provider-specific list or segment identifier. |
| `double_opt_in` | `true` | Signals double opt-in workflow to backend/worker. |
| `email` | `reader@example.org` | Required subscriber email address. |
| `first_name` | `Alex` | Optional personalization field. |
| `topics[]` | `safety`, `routes`, `gear`, `destinations`, `research` | Multi-select topic preferences. |
| `gdpr_consent` | `accepted` | Explicit GDPR consent confirmation flag. |

## Supported External Provider Options

### Option A — Listmonk (Self-Hosted Open Source, EU/GDPR-First)
1. Deploy Listmonk on an EU server with TLS and SPF/DKIM/DMARC configured for `skimo.info`.
2. Create three **opt-in (double opt-in)** public lists: `SKIMO English`, `SKIMO Deutsch`, `SKIMO Français`.
3. Point `newsletter.segments.<lang>.endpoint` to a thin HTTPS reverse proxy / Cloudflare Worker that forwards subscriptions to Listmonk's public subscription API (`/api/public/subscription`) with `list_uuids` and `attribs.topics`.
4. Set `unsubscribe_url` and `manage_preferences_url` to your Listmonk subscription management URLs.

### Option B — Brevo / MailerLite / Buttondown via Serverless Function
1. Create three independent language lists/tags (`EN`, `DE`, `FR`) and enable mandatory **Double Opt-In** in the provider dashboard.
2. Create a lightweight serverless endpoint (Cloudflare Workers, Netlify Functions, or Vercel Functions) holding the provider API key in server-side environment variables.
3. Configure CORS to allow `https://skimo.info`, map `language`, `list_id`, `topics[]`, and `gdpr_consent` to the provider's DOI subscription endpoint, and return HTTP `200`/`201` JSON on success.
4. Enter the public HTTPS endpoint URLs in `_config.yml` and rebuild the site.

## Unsubscribe & Data Rights

- Every dispatched email must include an RFC 8058 `List-Unsubscribe` header and a localized one-click unsubscribe link.
- Setting `newsletter.unsubscribe_url` and `newsletter.manage_preferences_url` automatically surfaces direct preference-management and unsubscribe buttons inside every localized newsletter form.

## Federation News Feeds on Newsletter Pages

The public `/feed/` hub displays a curated **Federation News Feed** for alpine sports and institutions commonly practiced alongside ski mountaineering (ISMF, UIAA, UIAA Ice Climbing, FIS, World Climbing, IFMGA/UIAGM, UIMLA, ICAR/IKAR).

Architecture:

1. Shared public page: `feed.md` → `/feed/` (with `redirect_from` for former newsletter URLs).
2. Draft subscription forms: `_drafts/en/newsletter-subscription.md` (not published in production builds).
3. Source catalog: `_data/federation_feeds.yml` (official websites + public RSS/Atom URLs when available).
4. Build-time fetcher: `scripts/fetch-federation-feeds.py` writes `_data/generated/federation_news.yml` with title/link/date only (never full article HTML or subscriber data).
5. Presentation: `_includes/federation-news.html` renders a merged chronological list plus per-source cards.
6. CI refresh: `.github/workflows/jekyll.yml` runs the fetcher before every Jekyll build (push, PR, and hourly `0 * * * *` UTC schedule). Individual feed failures are non-fatal; the last committed snapshot keeps the site buildable.

Editorial independence:

- SKIMO is not affiliated with these federations.
- Sources without a reliable public RSS feed appear as portal links only (currently FIS, World Climbing, and ICAR).
- Password-protected / “Protected:” feed titles are filtered out automatically.
