## ADDED Requirements

### Requirement: Root icons are served publicly
`GET` and `HEAD` on `/favicon.ico` and `/apple-touch-icon.png` SHALL return 200 without a session, with
`image/x-icon` and `image/png` respectively, the same bytes as `frontend/static/assets/`, `Cache-Control: no-cache`,
and no `Set-Cookie` header.

#### Scenario: Anonymous request with the gate on
- **WHEN** an unauthenticated client requests either path with `AUTH_DISABLED=false`
- **THEN** the response is 200 with the right content type and no `Set-Cookie`

#### Scenario: HEAD
- **WHEN** an unauthenticated client sends HEAD to either path
- **THEN** the response is 200 with the same content type and no body

### Requirement: Only the exact paths are public
The two paths SHALL be exact entries in the public set, never a prefix rule. No other path becomes public.

#### Scenario: Neighbouring paths
- **WHEN** an unauthenticated client requests `/favicon.ico.bak`, `/favicon.ico/x` or `/apple-touch-icon.png/x`
- **THEN** it is redirected to `/auth/login` (an `/api` path still gets 401)
