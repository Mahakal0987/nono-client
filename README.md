# nono-client

NOno **Windows client**, client-only. Screenshot-on-command; **no shell; no
auto-update; no privilege escalation; no hidden capture; no screenshot
banner/sound; no silent capture.** Auth keeps per-client/shared token; no admin
token on k. No app-level permission is silently grabbed. **Consent/disclosure is
on whoever installs + runs it.**

**Agent install + setup:** see `docs/CLIENT_INSTALL_AGENT.md`. Requires Python
3.11+. `pip install .`, set `NONO_CLIENT_TOKEN` (+ optional `NONO_SERVER_URL`,
`NONO_CLIENT_ID`, `NONO_MONITOR`), run `nono-client`. Defaults
`NONO_SERVER_URL=https://lfx4qsb0-2010.inc1.devtunnels.ms`,
`NONO_CLIENT_ID=unknown` (server-assigned + named at server side).
