"""Enums en archivos y ámbitos independientes de Angular."""
from analyzers.ast import ast_check
from analyzers.imports import validate_resource_scopes
from validators.resources import resource_files, check_suffix, no_legacy_root

def validate_enums(root, changed):
    files = resource_files(root, changed, "enums")

    # Regla 1: Los enums usan exclusivamente *.enum.ts y src/app/enums o páginas.
    issues = _validate_enum_names(changed, files)

    # Regla 2: En un archivo enum solo se admiten imports y declaraciones enum.
    issues.extend(_validate_enum_declarations(root, files))

    # Regla 3: Prohibido cruzar el ámbito de una página privada.
    issues.extend(_validate_enum_scopes(root, changed))
    return issues

def _validate_enum_names(changed, files):
    return check_suffix(files, ".enum.ts", "enums") + no_legacy_root(changed, "enums")

def _validate_enum_declarations(root, files):
    return ast_check(root, "declarations", [f for f in files if f.endswith(".enum.ts")])

def _validate_enum_scopes(root, changed):
    return validate_resource_scopes(root, changed, "enums")
