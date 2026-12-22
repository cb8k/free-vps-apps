# vps-status (Cloady)

Tiny status board for the free VPS tiers claimed 2026-12-22. Node stdlib only, zero dependencies.

- `node server.js` — listens on `0.0.0.0:$PORT` (default 3000)
- `/` — dashboard page (bright theme)
- `/health` — JSON health check
- `/api/status` — JSON status snapshot (update when the keepalive patrol reports a change)

Deploy on Cloady: New application → paste this repo URL → region JPN1, workspace
workspace-j4hqag, environment production. Free tier: 0.5 vCPU / 1 GB RAM / 5 GB disk.
App pauses after 7 days without traffic — visiting the page counts as traffic.
