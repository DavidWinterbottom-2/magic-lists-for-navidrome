Migrations: none
Decisions: see proposal.md "Decisions" (1-4 agreed at define, 5-9 proposed at spec).

## 1. Source and generator (tests first)
- [ ] 1.1 `tests/test_icons.py` per the `app-icons` spec: sizes, ICO set {16,32,48}, manifest icons exist at declared sizes, corner alpha (rounded 0, touch/maskable opaque amber), maskable safe circle, head links present and targets exist, generator does not contain the monogram drawing. Verify: fails on current files, before 1.2.
- [ ] 1.2 Add `frontend/static/assets/icon.svg` (the issue's SVG verbatim). Rewrite `scripts/generate-icons.py` (Chromium/Playwright render per size, `rx=0` touch icon, scaled maskable, Pillow packs ICO 16/32/48), run it, commit the outputs and `icon-32.png`. Verify: 1.1 passes; screenshot 180/32/16 px and look at the 16 px render myself.
- [ ] 1.3 Add the 32x32 PNG link to `frontend/templates/index.html`. Verify: head-link test passes; existing `RootIconTests` pass unchanged.

## 2. Release
- [ ] 2.1 `bump-my-version bump patch` (0.7.3 -> 0.7.4), full suite and coverage gate, CI green. Verify: `version-bumped` passes. No CHANGELOG exists, none added.
- [ ] 2.2 Docs: `grep -rn "ML\b\|monogram\|generate-icons" README.md docs` and update any hit. Verify: grep result noted in the PR.

## 3. Deploy (after merge)
- [ ] 3.1 Pi: `python3 scripts/check-app-icons.py --only magiclists` (docker-infra) passes via the orchestrator bridge; David confirms the icon in a tab (hard refresh), on an iPhone (re-add shortcut) and as the installed PWA on Android. Archive the change; record cost vs estimate. Tell docker-infra#543 the touch icon is square.

## Cost estimate (remaining, list price, indicative)
Implement ~30-45 calls (render loop, screenshots): about $3-5. Test + review (code, security, documentation): $3-5. Deploy/archive: about $1-2. Total about **$7-12**. A fresh session per stage avoids cache-expiry cost; carrying one session through would save roughly 30% of context re-reads.
