from __future__ import annotations
import io
import mss
import mss.tools
from PIL import Image

def capture_png(monitor: int=0) -> bytes:
    with mss.mss() as sct:
        target = sct.monitors[monitor] if monitor < len(sct.monitors) else sct.monitors[0]
        shot = sct.grab(target)
        try:
            img = Image.frombytes('RGB', shot.size, shot.rgb)
            buf = io.BytesIO()
            img.save(buf, format='PNG')
            return buf.getvalue()
        except Exception:
            return mss.tools.to_png(shot.rgb, shot.size)
