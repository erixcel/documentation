"""Comprobaciones compartidas de carpetas y sufijos Angular."""
from pathlib import PurePosixPath

def resource_files(root, changed, segment):
    """Archivos TypeScript modificados en cualquier carpeta con ese nombre."""
    return sorted(name for name in changed
                  if name.startswith("src/") and name.endswith(".ts")
                  and segment in PurePosixPath(name).parts[:-1] and (root / name).is_file())

def check_suffix(files, suffix, segment):
    return [name + ": [suffix] los archivos de " + segment + "/ deben terminar en " + suffix + "."
            for name in files if not name.endswith(suffix)]

def no_legacy_root(changed, folder):
    return [name + ": [placement] Erixcel Angular ubica " + folder +
            " compartidos en src/app/" + folder + "/ o en el ámbito de la página, no directamente en src/" + folder + "/."
            for name in sorted(changed) if name.startswith("src/" + folder + "/") and not name.endswith("/")]
