#!/usr/bin/env python3
"""Captura cambios Angular al inicio del turno."""
import json
import sys
from common.discovery import project_for
from common.snapshot import store

def main():
    try:
        payload = json.load(sys.stdin)
        if payload.get("hook_event_name") == "UserPromptSubmit":
            root = project_for(payload)
            if root is not None:
                store(payload, root)
        print("{}")
    except Exception as exc:
        print(json.dumps({"systemMessage": "Erixcel Angular: snapshot incompleto (" + type(exc).__name__ + ")."}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
