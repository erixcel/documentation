"""Componentes Angular standalone: una clase, contratos en interfaces."""
import re
from pathlib import PurePosixPath
from common.discovery import files_in, source
from analyzers.ast import ast_check
from analyzers.imports import validate_resource_scopes

def validate_components(root, changed):
    files = _component_files(root, changed)

    # Regla 1: El archivo de cada componente usa el nombre de su carpeta.
    issues = _validate_component_names(files)

    # Regla 2: Solo se admite una clase @Component sin types/interfaces externos.
    issues.extend(_validate_component_declarations(root, files))

    # Regla 3: Los componentes privados de páginas no pueden cruzar ámbitos.
    issues.extend(_validate_component_scopes(root, changed))
    return issues

def _component_files(root, changed):
    result = []
    for name in files_in(root, changed):
        parts = PurePosixPath(name).parts
        if "components" not in parts or name.endswith((".service.ts", ".guard.ts", ".function.ts", ".interface.ts", ".enum.ts")):
            continue
        if re.search(r"@\s*Component\s*\(", source(root, name)):
            result.append(name)
    return result

def _validate_component_names(files):
    issues = []
    for name in files:
        parts = PurePosixPath(name).parts
        expected = parts[-2] + ".ts"
        if parts[-1] != expected:
            issues.append(name + ": [component-name] usa " + expected + " (Angular moderno: sin .component.ts).")
    return issues

def _validate_component_declarations(root, files):
    return ast_check(root, "declarations", files)

def _validate_component_scopes(root, changed):
    return validate_resource_scopes(root, changed, "components")
