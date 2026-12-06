"""Captura rutas y hashes, nunca contenido de archivos."""
import hashlib
import json
import os
from pathlib import Path
from tempfile import gettempdir
from common.discovery import discover
STATE = Path(os.environ.get("TMPDIR", gettempdir())) / "erixcel-angular"

def snapshot(root):
    result = {}
    for name, path in discover(root).items():
        try:
            result[name] = "<directory>" if path.is_dir() else hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError:
            result[name] = "<unreadable>"
    return result

def _state_path(payload, root):
    session = str(payload.get("session_id") or payload.get("conversation_id") or "local")
    key = hashlib.sha256(json.dumps([str(root), session]).encode()).hexdigest()
    return STATE / (key + ".json")

def store(payload, root):
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = _state_path(payload, root)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps({"root": str(root), "files": snapshot(root)}), encoding="utf-8")
    os.chmod(temp, 0o600)
    temp.replace(path)

def load(payload, root):
    try:
        value = json.loads(_state_path(payload, root).read_text(encoding="utf-8"))
        return value.get("files") if value.get("root") == str(root) else None
    except (OSError, ValueError, TypeError):
        return None
