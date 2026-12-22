---
type: Concept
title: "Feedback (Help > Leave your feedback)"
description: The feedback dialog, the local relay to the author's feedback API, idempotency, errors and privacy.
tags: [feedback, ui, api, privacy]
---

# Feedback

**Help ▸ Leave your feedback** (`Ajuda ▸ Deixe seu Feedback`, command `feedback`) opens
`web/src/components/FeedbackDialog.tsx`. Same contract and behaviour as AskrGarden and PBrokkR; the `origin` sent to
the API is the app's slug (`APP_SLUG`).

| Field | Rule |
| --- | --- |
| Name | required in the form, up to 120 characters; remembered in localStorage (`<slug>.feedback.contact`) with the e-mail |
| E-mail | required, checked locally; trimmed and lowercased by the server |
| Kind | `general`, `bug`, `feature`, `suggestion`, `complaint`, `other` |
| Rating | 1 to 5 stars, required |
| Comments | required in the form, up to 2000 characters |
| Liked / Disliked | optional, behind "I want to fill in optional fields", up to 1000 characters each |

The page posts to the local server (`POST /api/feedback`). `ymirland/feedback.py` validates it the way the API does
(a form error costs no request) and relays it with urllib to `https://api.zapbot.sims.dev.br/feedbacks`
(`<SLUG>_FEEDBACK_URL` overrides it). Only these keys leave the computer:

```json
{"origin": "<slug>", "type": "...", "rating": 1, "email": "...", "name": "...", "comment": "...",
 "liked": "...", "disliked": "...", "client": {"platform": "windows|macos|linux", "appVersion": "<__version__>", "locale": "pt-BR|en"}}
```

**A new app's origin must be accepted by the API before real submissions work** (ask the owner to register it; until
then the API answers 400 and the dialog shows "The service refused the feedback").

## Idempotency and errors

One UUID v4 per logical submission, sent as `Idempotency-Key`. A retry after offline, 429 or 5xx reuses it (the API
answers 200 if it already stored it, which counts as success); after a 400 nothing was stored and the next try gets a
new key. Opening the dialog again starts a new submission.

| API answer | Local answer (`error`, shown as `feedbackError<Code>`) |
| --- | --- |
| 201 / 200 | 201 `{status, id}`; the dialog closes and a toast thanks the user |
| 400, 413 | 400 `rejected`, with the API's message as detail |
| 429 | 429 `rateLimited`, `retry_after` from `Retry-After` |
| 5xx | 502 `server` |
| no connection / timeout (20 s) | 502 `offline` |
| local validation | 400 `type`, `rating`, `email`, `comment`, `tooLong` (detail = field) or `key` |

The text stays in the form after any error.

## Privacy

This is the only network request the app makes, and only on **Send**. The About dialog says so. Never sent: user
ids, IP or network metadata, paths, documents. Tests use a local fake API (`tests/test_feedback.py`); no test calls
the real one.
