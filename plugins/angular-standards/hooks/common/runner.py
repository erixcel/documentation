"""Orquestador de Hooks Angular: ninguna corrección automática."""
import json
import sys
from pathlib import Path
from common.discovery import is_angular, project_for
from common.snapshot import load, snapshot
from common.reporter import reason
from validators.registry import CHECKS

def stop(payload, kind):
    if payload.get("hook_event_name") != "Stop":
        return {}
    root = project_for(payload)
    if root is None:
        return {}
    before = load(payload, root)
    if before is None:
        return {}
    after = snapshot(root)
    changed = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    issues = CHECKS[kind](root, changed)
    if not issues:
        return {}
    message = reason(kind, issues)
    return {"systemMessage": message} if payload.get("stop_hook_active") else {"decision": "block", "reason": message}

def run(kind):
    if len(sys.argv) >= 3 and sys.argv[1] == "--check":
        root = Path(sys.argv[2]).resolve()
        if not is_angular(root):
            print("Erixcel Angular: proyecto Angular no reconocido.")
            return 2
        issues = CHECKS[kind](root, set(snapshot(root)))
        if issues:
            print("\n".join(issues))
            return 1
        print("Erixcel Angular " + kind + ": OK")
        return 0
    try:
        payload = json.load(sys.stdin)
        print(json.dumps(stop(payload, kind), ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"systemMessage": "Erixcel Angular: validación incompleta (" + type(exc).__name__ + ")."}))
    return 0
