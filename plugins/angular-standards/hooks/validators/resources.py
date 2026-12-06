"""Comprobaciones compartidas de carpetas y sufijos Angular."""
from pathlib import PurePosixPath

def resource_files(root, changed, segment):
    """Archivos TypeScript modificados en cualquier carpeta con ese nombre."""
    result = []
    for name in changed:
        parts = PurePosixPath(name).parts
        if not (name.startswith("src/") and name.endswith(".ts") and (root / name).is_file()):
            continue
        if segment not in parts[:-1]:
            continue
        pos = parts.index(segment)
        # Subcarpetas de responsabilidad dentro de services/ o components/
        # no son archivos de Service ni de Component por estar anidadas ahí.
        nested_resources = {"interfaces", "functions", "enums", "components", "guards", "layout", "hooks", "stores"}
        if segment in {"services", "components"} and any(p in nested_resources for p in parts[pos+1:-1]):
            continue
        result.append(name)
    return sorted(result)

def check_suffix(files, suffix, segment):
    return [name + ": [suffix] los archivos de " + segment + "/ deben terminar en " + suffix + "."
            for name in files if not name.endswith(suffix)]

def no_legacy_root(changed, folder):
    return [name + ": [placement] Erixcel Angular ubica " + folder +
            " compartidos en src/app/" + folder + "/ o en el ámbito de la página, no directamente en src/" + folder + "/."
            for name in sorted(changed) if name.startswith("src/" + folder + "/") and not name.endswith("/")]
