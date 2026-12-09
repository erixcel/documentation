#!/usr/bin/env python3
"""Independent internal Type validation hook (Codex Stop)."""
from validators.types import validate_types
from common.runner import run

if __name__ == "__main__":
    raise SystemExit(run(
        "Type", "type.ts", validate_types,
        "https://docs.erixcel.com/desarrollo/nestjs/src/types/index",
    ))
