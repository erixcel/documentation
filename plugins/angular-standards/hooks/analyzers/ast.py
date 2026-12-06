"""Ejecuta AST real TypeScript/Angular instalado en el proyecto."""
import json
import subprocess
from pathlib import Path

def ast_check(root, kind, paths):
    files = sorted(set(paths))
    if not files:
        return []
    script = Path(__file__).with_name("typescript-ast.mjs")
    try:
        result = subprocess.run(["node", str(script), str(root), kind, *files],
                                capture_output=True, text=True, timeout=35, check=False)
        if result.returncode:
            return ["Angular AST: error en " + kind + "; instala TypeScript y @angular/compiler. " +
                    (result.stderr.strip().splitlines()[-1] if result.stderr.strip() else "")]
        return [f"{x['file']}:{x['line']}: {x['rule']}" for x in json.loads(result.stdout)]
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return ["Angular AST: fallo de análisis; comprueba Node.js y dependencias del frontend."]
