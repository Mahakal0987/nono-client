from __future__ import annotations
import os
import sys
from .client import WindowsClient
from .transport import Transport

DEFAULT_SERVER_URL = 'https://lfx4qsb0-2010.inc1.devtunnels.ms'

def main() -> int:
    server_url = os.environ.get('NONO_SERVER_URL', DEFAULT_SERVER_URL)
    client_id = os.environ.get('NONO_CLIENT_ID', 'unknown')
    client_token = os.environ.get('NONO_CLIENT_TOKEN')
    monitor = int(os.environ.get('NONO_MONITOR', '0'))
    if not client_token:
        print('Set NONO_CLIENT_TOKEN (shared client_token or per-client secret from server_data/config.json). No admin token on k.', file=sys.stderr)
        return 2
    print(f'[NOno] server: {server_url}')
    transport = Transport(server_url, client_id, client_token)
    while not transport.health():
        import time
        time.sleep(3.0)
    assigned = transport.register(client_id) or client_id
    print(f'[NOno] registered as client_id={assigned!r}; waiting for server-assigned name. kill_state will sync.')
    WindowsClient(transport, monitor=monitor).run()
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
