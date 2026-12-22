# pinglog (Altare)

Tiny ping/uptime logger for the Altare Always Free sandbox. Python stdlib only,
zero third-party dependencies.

- `python3 app.py` — listens on `0.0.0.0:$PORT` (Altare allocates the port; default 8080)
- `/` — dashboard (uptime, ping count, recent pings, ping form)
- `/ping?from=label` — record a ping, returns JSON
- `/health` — JSON health check
- `/log` — recent pings as JSON

Data: appended to `pings.jsonl` next to app.py (survives restarts).

Deploy on Altare (server template route): console → new server → Python template →
256–512 MB RAM, 25% CPU, 2 GB disk → note the allocated address/port in Network →
upload app.py + requirements.txt + start.sh via file manager → Startup command
`bash start.sh` (recovery loop: restarts app.py if it crashes; there is no systemd) →
Start → visit `http://<server-address>:<port>`.

Alternative: Altare App Hosting from the GitHub repo (Apps → New app → GitHub repo) —
gives an HTTPS `*.go.altare.global` address, no idle sleep; Procfile included for it.
