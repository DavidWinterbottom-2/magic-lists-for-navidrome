Migrations: none
Decisions: see proposal.md "Decisions (agreed at spec)" (1 HEAD via api_route, 2 real-app test).

## 1. Public routes (tests first)
- [x] 1.1 Tests in `tests/test_auth.py`: `_is_public` true for the two exact paths, false for `/favicon.ico.bak`, `/favicon.ico/x`, `/apple-touch-icon.png/x`; gated app serves both with 200, content type, `Cache-Control: no-cache`, no `Set-Cookie`, for GET and HEAD; neighbours redirect to `/auth/login`. Verify: new tests fail before 1.2, pass after.
- [x] 1.2 Add both paths to `_PUBLIC_EXACT`; add the two `api_route(methods=["GET","HEAD"])` handlers in `backend/main.py` returning `FileResponse` from `frontend/static/assets/`. Verify: 1.1 passes; one test uses the real `backend.main.app` (gate on) so the route file paths are exercised; served bytes equal the asset files.

## 2. Release
- [x] 2.1 `bump-my-version bump patch` (0.7.2 → 0.7.3), full test suite and coverage gate, CI green. Verify: `version-bumped` passes. No CHANGELOG exists, none added.
- [x] 2.2 Mention in `docs/` only if a doc lists public paths (`grep -rn "sw.js" docs README.md`). Verify: grep result noted in the PR.
  - Result: `README.md` listed the public paths; updated. `docs/` has no `sw.js` mention.

## 3. Deploy (after merge)
- [ ] 3.1 Pi: `python3 scripts/check-app-icons.py --only magiclists` (docker-infra) all ✅ via the orchestrator bridge; David confirms the icon in a browser tab and on an iPhone. Archive change; record cost vs estimate.

## Cost estimate (remaining, list price, indicative)
Implement: ~25–40 calls, about $2–4. Test + review agents (small: code, security, docs): $2–4. Deploy/archive: ~$1. Total about **$5–9**. A fresh session per stage avoids cache-expiry cost.
