from __future__ import annotations
import re
from enum import Enum
PROTOCOL_VERSION = 1
APP_NAME = 'NOno'

class Command(str, Enum):
    PING = 'ping'
    TAKE_SCREENSHOT = 'take_screenshot'
    STOP = 'stop'
ADMIN_ENQUEUEABLE = {Command.PING, Command.TAKE_SCREENSHOT}
FORBIDDEN_COMMANDS = {'shell', 'exec', 'run', 'cmd', 'powershell', 'system', 'eval', 'update', 'auto_update', 'install', 'disable', 'uninstall', 'hide'}

def is_valid_command(name: object) -> bool:
    if not isinstance(name, str):
        return False
    if name in FORBIDDEN_COMMANDS:
        return False
    try:
        return Command(name) in ADMIN_ENQUEUEABLE
    except ValueError:
        return False
CLIENT_ID_MAX_LEN = 128
PROTOCOL_HEADER = 'X-Nono-Protocol'
_CLIENT_ID_RE = re.compile('[A-Za-z0-9_-]+')

def clamp_client_id(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or len(value) > CLIENT_ID_MAX_LEN:
        return None
    if not _CLIENT_ID_RE.fullmatch(value):
        return None
    return value
