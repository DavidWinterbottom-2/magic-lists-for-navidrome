## Why

Browsers and iOS request `/favicon.ico` and `/apple-touch-icon.png` at the site root without a session.
Today both 307 to `/auth/login`, so the Pi icon audit (docker-infra `scripts/check-app-icons.py`) fails for
magiclists and docker-infra#396 cannot close. The linked icons under `/static/assets/` already pass.
Issue: #61.

## What Changes

- **Add** two explicit routes in `backend/main.py` (`GET` and `HEAD`) serving
  `frontend/static/assets/favicon.ico` (`image/x-icon`) and `apple-touch-icon.png` (`image/png`) with
  `Cache-Control: no-cache`, like `/sw.js`. One copy of the artwork; no new files.
- **Add** `/favicon.ico` and `/apple-touch-icon.png` as exact entries in `_PUBLIC_EXACT` in `backend/auth.py`.
- **Add** tests in `tests/test_auth.py`.
- **Bump** patch version 0.7.2 → 0.7.3.

## Non-goals

No prefix rule, no other path becomes public, `/api` and all other routes keep today's auth. No new artwork,
no manifest or head-link change, no cookie/session change.

## Capabilities

### New Capabilities
- `root-icons`: public root-level icon routes.

## Decisions (agreed at spec)

1. HEAD is served by registering both routes with `api_route(methods=["GET","HEAD"])`; FastAPI's `@app.get` answers HEAD with 405.
2. One test drives the real `backend.main.app` with the gate on, besides the stub app, so the real file paths and bytes are covered.
