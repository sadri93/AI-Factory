import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from mission_engine.redaction import redact_text


def publish_bytes(destination: Path, content: bytes) -> Path:
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, delete=False) as temporary:
        pending = Path(temporary.name)
        try:
            temporary.write(content)
            temporary.close()
            os.replace(pending, destination)
        finally:
            pending.unlink(missing_ok=True)
    return destination


def publish_text(destination: Path, text: str) -> Path:
    return publish_bytes(destination, redact_text(text).encode())
