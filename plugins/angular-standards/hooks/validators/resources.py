"""Comprobaciones compartidas de carpetas y sufijos Angular."""
from pathlib import PurePosixPath

def resource_files(root, changed, segment):
    """Archivos TypeScript modificados dentro del directorio de un recurso."""
    result = []
    for name in changed:
        if not (name.startswith("src/") and name.endswith(".ts") and (root / name).is_file()):
            continue
        folders = PurePosixPath(name).parts[:-1]
        if folders[:3] == ("src", "app", "pages"):
            # Las carpetas que siguen a pages/ son nombres de vistas.
            page_end = 4
            while page_end + 1 < len(folders) and folders[page_end] == "pages":
                page_end += 2
            folders = folders[page_end:]
        if segment not in folders:
            continue
        pos = folders.index(segment)
        # Subcarpetas de responsabilidad dentro de services/ o components/
        # no son archivos de Service ni de Component por estar anidadas ahí.
        nested_resources = {"interfaces", "functions", "enums", "components", "guards", "layout", "hooks", "stores"}
        if segment in {"services", "components"} and any(folder in nested_resources for folder in folders[pos+1:]):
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
