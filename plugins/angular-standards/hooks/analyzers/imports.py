"""Análisis estático de imports y ámbito mínimo compartido en Angular."""
import os
import re
from pathlib import PurePosixPath
from common.discovery import files_in, source

IMPORTS = re.compile(r'''(?:import|export)\s+(?:[\s\S]*?\s+from\s*)?['"]([^'"]+)['"]''')
RESOURCES = {"functions", "interfaces", "enums", "components", "services", "guards"}

def _page_scope(path):
    parts = PurePosixPath(path).parts
    if len(parts) < 5 or parts[:3] != ("src", "app", "pages"):
        return None
    end = 4
    while end + 1 < len(parts) and parts[end] == "pages":
        end += 2
    return "/".join(parts[:end])

def _private_resource(path):
    parts = PurePosixPath(path).parts
    if parts[:3] != ("src", "app", "pages"):
        return None
    if not any(part in RESOURCES for part in parts[4:-1]):
        return None
    return _page_scope(path)

def _resolve(source_file, specifier):
    if specifier.startswith("."):
        base = str(PurePosixPath(source_file).parent)
        return os.path.normpath(base + "/" + specifier).replace("\\", "/")
    aliases = {
        "@app/": "src/app/", "@function/": "src/app/functions/",
        "@enum/": "src/app/enums/", "@interface/": "src/interfaces/",
        "@interfaces/": "src/interfaces/", "@services/": "src/services/",
        "app/": "src/app/", "src/": "src/",
    }
    for prefix, value in aliases.items():
        if specifier.startswith(prefix):
            return value + specifier[len(prefix):]
    return None

def _target(resolved, candidates):
    return next((name for name in (resolved, resolved + ".ts",
                 resolved + ".tsx", resolved + "/index.ts") if name in candidates), None)

def validate_resource_scopes(root, changed, resource_folder):
    """Verifica solo imports resolubles; usos dinámicos requieren revisión manual."""
    changed_sources = files_in(root, changed)
    if not changed_sources:
        return []
    inspect_all = any("/" + resource_folder + "/" in name for name in changed_sources)
    candidates = {p.relative_to(root).as_posix() for p in (root / "src").rglob("*.ts")}
    sources = sorted(candidates) if inspect_all else changed_sources
    issues = []
    for consumer in sources:
        content = source(root, consumer)
        if consumer.endswith("/index.ts") and "/pages/" in consumer:
            if "/" + resource_folder + "/" in consumer and re.search(r"\bexport\s+(?:\*|\{)[^;]*\bfrom\b", content):
                issues.append(consumer + ": [scope-barrel] No reexportes recursos privados mediante index.ts.")
        for match in IMPORTS.finditer(content):
            resolved = _resolve(consumer, match.group(1))
            if resolved is None:
                continue
            target = _target(resolved, candidates)
            if not target or "/" + resource_folder + "/" not in target:
                continue
            owner = _private_resource(target)
            if owner and not consumer.startswith(owner + "/"):
                line = content.count("\n", 0, match.start()) + 1
                issues.append(
                    f"{consumer}:{line}: [scope] {target} es privado de {owner}. "
                    "Muévelo al ancestro común más cercano de sus consumidores, "
                    "actualiza los imports y evita duplicarlo o reexportarlo."
                )
    return sorted(set(issues))
