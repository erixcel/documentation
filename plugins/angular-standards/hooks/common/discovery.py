"""Descubrimiento de proyectos Angular y archivos."""
import json
from pathlib import Path
SKIP = {"node_modules", "dist", "coverage", ".git", ".angular", ".tmp"}

def is_angular(root):
    try:
        p = json.loads((root / "package.json").read_text(encoding="utf-8"))
        deps = {**p.get("dependencies", {}), **p.get("devDependencies", {})}
        return "@angular/core" in deps and (root / "angular.json").is_file() and (root / "src").is_dir()
    except (OSError, ValueError, TypeError):
        return False

def project_for(payload):
    cwd = payload.get("cwd")
    if not isinstance(cwd, str) or not cwd:
        return None
    here = Path(cwd).resolve()
    if not here.is_dir():
        return None
    for folder in (here, *here.parents):
        if is_angular(folder):
            return folder
    matches = []
    for child in sorted(here.iterdir()):
        if child.is_symlink() or not child.is_dir() or child.name in SKIP:
            continue
        if is_angular(child):
            matches.append(child)
        else:
            for sub in sorted(child.iterdir()):
                if sub.is_dir() and not sub.is_symlink() and sub.name not in SKIP and is_angular(sub):
                    matches.append(sub)
    return matches[0] if len(matches) == 1 else None

def discover(root):
    result = {}
    src = root / "src"
    if not src.is_dir():
        return result
    result["src/"] = src
    for path in src.rglob("*"):
        if path.is_symlink() or any(part in SKIP or part.startswith(".") for part in path.relative_to(src).parts):
            continue
        if path.is_dir():
            result[path.relative_to(root).as_posix() + "/"] = path
        elif path.is_file() and path.suffix in {".ts", ".tsx", ".html", ".css", ".json"}:
            result[path.relative_to(root).as_posix()] = path
    return result

def source(root, rel):
    try:
        return (root / rel).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""

def files_in(root, changed, suffixes=(".ts",)):
    return sorted(name for name in changed if name.startswith("src/") and name.endswith(suffixes) and (root / name).is_file() and not (root / name).is_symlink())
