from __future__ import annotations
import requests
from nono_common.protocol import PROTOCOL_HEADER, PROTOCOL_VERSION

class Transport:

    def __init__(self, base_url: str, client_id: str, client_token: str, timeout: float=10.0):
        self.base_url = base_url.rstrip('/')
        self.client_id = client_id
        self.token = client_token
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({'Authorization': f'Bearer {client_token}', 'X-Client-Id': client_id, PROTOCOL_HEADER: str(PROTOCOL_VERSION), 'User-Agent': 'NOno-client'})
        self._session.verify = True

    def register(self, client_id: str | None=None, client_token: str | None=None) -> dict | None:
        try:
            r = self._session.post(f'{self.base_url}/client/register', json={'client_id': client_id or self.client_id, 'client_token': client_token or self.token}, timeout=self.timeout)
            if r.ok:
                data = r.json()
                assigned = data.get('client_id')
                if assigned:
                    self.client_id = assigned
                    self._session.headers['X-Client-Id'] = assigned
                return data
        except (requests.RequestException, ValueError):
            return None
        return None

    def health(self) -> bool:
        try:
            r = self._session.get(f'{self.base_url}/health', timeout=self.timeout)
            return r.ok and r.json().get('ok') is True
        except (requests.RequestException, ValueError):
            return False

    def heartbeat(self, k_os: str, app_version: str) -> str | None:
        try:
            r = self._session.post(f'{self.base_url}/client/heartbeat', json={'k_os': k_os, 'app_version': app_version, 'client_id': self.client_id}, timeout=self.timeout)
            if r.ok:
                return r.json().get('kill_state')
        except (requests.RequestException, ValueError):
            return None
        return None

    def get_public_key(self) -> bytes | None:
        try:
            r = self._session.get(f'{self.base_url}/client/public_key', timeout=self.timeout)
            if r.ok:
                return r.content
        except requests.RequestException:
            return None
        return None

    def next_command(self) -> str | None:
        try:
            r = self._session.get(f'{self.base_url}/client/commands', timeout=self.timeout)
            if r.ok:
                return r.json().get('command')
        except (requests.RequestException, ValueError):
            return None
        return None

    def send_command_result(self, command: str, ok: bool) -> None:
        try:
            self._session.post(f'{self.base_url}/client/command_result', json={'command': command, 'ok': ok}, timeout=self.timeout)
        except requests.RequestException:
            pass

    def send_screenshot(self, encrypted_blob: bytes) -> bool:
        try:
            r = self._session.post(f'{self.base_url}/client/screenshot', data=encrypted_blob, headers={'Content-Type': 'application/octet-stream'}, timeout=self.timeout * 3)
            return r.ok
        except requests.RequestException:
            return False
