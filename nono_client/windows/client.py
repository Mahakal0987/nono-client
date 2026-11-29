from __future__ import annotations
import platform
import sys
import time
from nono_common.crypto import encrypt_screenshot, load_public_key_pem
from nono_common.protocol import APP_NAME, PROTOCOL_VERSION, Command
from .screenshot import capture_png
from .transport import Transport
APP_VERSION = PROTOCOL_VERSION
k_OS = platform.system() or 'Windows'

class WindowsClient:

    def __init__(self, transport: Transport, *, heartbeat_interval: float=5.0, poll_interval: float=1.0, monitor: int=0):
        self.transport = transport
        self.heartbeat_interval = heartbeat_interval
        self.poll_interval = poll_interval
        self.monitor = monitor
        self._public_key = None
        self._kill_state = 'running'

    def _ensure_public_key(self):
        if self._public_key is None:
            pem = self.transport.get_public_key()
            if pem:
                self._public_key = load_public_key_pem(pem)
        return self._public_key

    def _handle_command(self, command: str) -> None:
        if command == Command.PING.value:
            self.transport.send_command_result(Command.PING.value, ok=True)
            return
        if command == Command.TAKE_SCREENSHOT.value:
            self._do_screenshot()
            return
        if command == Command.STOP.value:
            self._kill_state = 'stopped'
            self.transport.send_command_result(Command.STOP.value, ok=True)
            return
        self.transport.send_command_result(command, ok=False)

    def _do_screenshot(self) -> None:
        ok = False
        try:
            png = capture_png(self.monitor)
            public_key = self._ensure_public_key()
            if public_key is not None:
                blob = encrypt_screenshot(png, public_key)
                ok = self.transport.send_screenshot(blob)
        except Exception:
            ok = False
        self.transport.send_command_result(Command.TAKE_SCREENSHOT.value, ok=ok)

    def run(self) -> None:
        next_heartbeat = 0.0
        print(f'[{APP_NAME}] connected-client mode. No shell, no auto-update, no hidden capture.')
        print(f"[{APP_NAME}] k can't disable; parent has kill switch.")
        while True:
            now = time.time()
            if now >= next_heartbeat:
                self._kill_state = self.transport.heartbeat(k_OS, str(APP_VERSION)) or self._kill_state
                next_heartbeat = now + self.heartbeat_interval
            if self._kill_state == 'stopped':
                time.sleep(1.0)
                continue
            if self._kill_state == 'running':
                command = self.transport.next_command()
                if command:
                    self._handle_command(command)
                else:
                    time.sleep(self.poll_interval)
            else:
                time.sleep(self.poll_interval)
