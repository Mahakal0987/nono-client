# Install the NOno client (agent instructions)

This repo is **client-only**. A NOno client connects OUT to a NOno **server**
(running on a host at localhost and exposed via a dev tunnel) and only accepts
two commands: `ping` and `take_screenshot`. **No shell. No auto-update. No
privilege escalation. No hidden capture.** (See "Honesty" below.)

## One-time setup (agent)

1. **Python 3.11+** + **pip** must be available. **`git` is NOT required.**
2. Install this package — pick one:
   - **No `git` (one command, downloads ZIP):**
     ```sh
     pip install https://github.com/Mahakal0987/nono-client/archive/refs/heads/master.zip
     ```
     (optional venv first: `python -m venv .venv` then `.venv\Scripts\pip.exe` / `.venv/bin/pip`.)
   - **No `git`, manual ZIP:** download `https://github.com/Mahakal0987/nono-client/archive/refs/heads/master.zip`
     (GitHub **Code → Download ZIP**; Windows `Invoke-WebRequest ... -OutFile nono-client.zip` + `Expand-Archive`),
     extract, then `pip install .` inside.
   - **From source folder** (already extracted): `pip install .`.
   - **With `git`:** `git clone https://github.com/Mahakal0987/nono-client && pip install ./nono-client`.
   - **Do NOT** use `pip install git+https://…` — that form **requires `git`.**
3. Provide configuration (env vars; nothing in repo):
   - `NONO_CLIENT_TOKEN` — **no longer required.** The client **self-generates a
     random token locally** (not from time; `secrets`, persisted `0600`, never
     printed; `NONO_CLIENT_STATE_DIR`, default `~/.nono-client`). You may set
     `NONO_CLIENT_TOKEN` to override. **Auth is NOT removed:** the client sends
     a **join request**; **admin must approve**; server then stores the client's
     self-generated token; commands/screenshots require it. **NOT `admin_token`.**
   - `NONO_SERVER_URL` — optional. **Defaults to
     `https://lfx4qsb0-2010.inc1.devtunnels.ms`.** Your server is on localhost
     and the tunnel forwards only the k API port: `https://lfx4qsb0-[port].inc1.devtunnels.ms/`
     (k API port `2010`; admin `2011` is localhost-only and **not** forwarded).
   - `NONO_CLIENT_ID` — optional, default `unknown`. **No client-side naming
     required.** First-time clients connect as `unknown`; the server assigns a
     stable id (`unknown-1`, …). **Naming happens at the server side only**
     (server admin sets a display name; see `POST /admin/rename`).
   - `NONO_MONITOR` — optional, `0`=all monitors, `1`=primary, …

## Run

```sh
nono-client            # or: python -m nono_client.windows
# console-script equivalents: nono-client-windows ; python -m nono_client.windows
```

On start it prints disclosure, waits for `/health`, **auto-connects**,
`POST /client/register`s (as `unknown` unless `NONO_CLIENT_ID` set; server
assigns `client_id`), prints `registered as client_id=…`, then heartbeats every
5s and polls `/client/commands` every 1s. Stop with Ctrl-C. It re-tries until
the server is reachable.

## Permissions

**No app-level permission is silently grabbed.** Screen capture uses `mss`
reading **your own** desktop session; there is no separate app permission this
tool flips on, and **no privilege escalation / no admin / no UAC bypass / no
OS-level grant**. On Windows you must run it in a session that can see the
screen. Nothing is hidden; the process is visible.

## Honesty (not stripped)

- **No remote shell / exec / eval; no auto-update; no auto-install; no hiding;
  no silent capture; no always-on recording; no idle indicator.** Only
  `ping` + `take_screenshot`; unknown commands are ignored; `kill_state`
  honored; **kill switch is server-side** (`/admin/pause|resume|stop`); this
  client cannot disable itself in-app (OS-level kill still possible); no
  privilege escalation.
- **No screenshot-time banner/sound** (removed in this build); nothing is shown
  at capture time. Capture is **not** signaled to the user on this client.
- Screenshots are captured in memory, **encrypted** (AES-256-GCM + RSA-OAEP)
  with the server's public key, sent over TLS; **nothing plaintext is written**
  on this machine; no screenshots stored client-side.
- **Transparency/consent responsibility is on whoever installs + runs this.**
  The original NOno project was "consented + transparent + k informed +
  nothing hidden + k_NOTICE"; **this build does not restore `k_NOTICE`, does
  not show a capture banner/sound, and makes no "nothing hidden / consented"
  claim.** Deciding who may run it and informing affected people is on you.

## Connect to the main server

- Server runs `nono_server` on localhost `127.0.0.1:2010` (k) / `127.0.0.1:2011`
  (admin, localhost-only). **Dev tunnel forwards ONLY the k port.** `NONO_SERVER_URL`
  = tunnel URL or `http://127.0.0.1:2010`.
- **No client token to provide.** The client self-generates its token; **admin
  must approve** the join; server then verifies it. **TLS verification is on;
  never disable.** Admin port not reachable by clients.

## Multiple clients

The server controls **many clients at once**: `/admin/status` lists all;
`POST /admin/command` to one `client_id`, a `client_ids` list, or broadcast
`client_id="*"`/`"all"` / `{"broadcast":true}`; kill switch applies to all.