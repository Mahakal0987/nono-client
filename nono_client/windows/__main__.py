from __future__ import annotations
import os
import secrets
import sys
import time
from pathlib import Path
from .client import WindowsClient
from .transport import Transport

DEFAULT_SERVER_URL = 'https://lfx4qsb0-2010.inc1.devtunnels.ms'

def _local_token() -> str:
    token = os.environ.get('NONO_CLIENT_TOKEN')
    if token:
        return token
    state_dir = Path(os.environ.get('NONO_CLIENT_STATE_DIR', Path.home() / '.nono-client'))
    state_dir.mkdir(parents=True, exist_ok=True)
    path = state_dir / 'client_token'
    if path.exists():
        existing = path.read_text(encoding='utf-8').strip()
        if existing:
            return existing
    token = secrets.token_urlsafe(32)
    path.write_text(token, encoding='utf-8')
    try:
        os.chmod(path, 0o600)
    except (OSError, NotImplementedError):
        pass
    return token

def main() -> int:
    server_url = os.environ.get('NONO_SERVER_URL', DEFAULT_SERVER_URL)
    client_id = os.environ.get('NONO_CLIENT_ID', 'unknown')
    client_token = _local_token()
    monitor = int(os.environ.get('NONO_MONITOR', '0'))
    print(f'[NOno] server: {server_url}')
    print('[NOno] no client token required; using a locally self-generated token. Requesting to join at admin panel...')
    transport = Transport(server_url, client_id, client_token)
    while not transport.health():
        time.sleep(3.0)
    assigned = client_id
    while True:
        info = transport.register(transport.client_id or assigned, client_token)
        if info:
            assigned = info.get('client_id') or assigned
            if info.get('approved'):
                break
        print(f'[NOno] join request pending as client_id={assigned!r}; approve in admin panel (POST /admin/approve). waiting...')
        time.sleep(3.0)
    transport.client_id = assigned
    transport._session.headers['X-Client-Id'] = assigned
    print(f'[NOno] approved + registered as client_id={assigned!r}; kill_state will sync.')
    WindowsClient(transport, monitor=monitor).run()
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
