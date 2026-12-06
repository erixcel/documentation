"""Contratos type e interface aislados de componentes Angular."""
from analyzers.ast import ast_check
from analyzers.imports import validate_resource_scopes
from validators.resources import resource_files, check_suffix

def validate_interfaces(root, changed):
    files = resource_files(root, changed, "interfaces")

    # Regla 1: Los contratos viven en interfaces/*.interface.ts.
    issues = _validate_interface_names(files)

    # Regla 2: Un archivo de interfaces no contiene clases, enums ni lógica ejecutable.
    issues.extend(_validate_interface_ast(root, files))

    # Regla 3: No importar contratos privados de otras páginas.
    issues.extend(_validate_interface_scopes(root, changed))
    return issues

def _validate_interface_names(files):
    return check_suffix(files, ".interface.ts", "interfaces")

def _validate_interface_ast(root, files):
    return ast_check(root, "declarations", [f for f in files if f.endswith(".interface.ts")])

def _validate_interface_scopes(root, changed):
    return validate_resource_scopes(root, changed, "interfaces")
