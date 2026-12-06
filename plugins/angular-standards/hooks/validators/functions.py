"""Funciones utilitarias de Angular: no clases ni tipos mezclados."""
from analyzers.ast import ast_check
from analyzers.imports import validate_resource_scopes
from validators.resources import resource_files, check_suffix, no_legacy_root

def validate_functions(root, changed):
    files = resource_files(root, changed, "functions")

    # Regla 1: Functions requiere *.function.ts, sin carpetas src/functions heredadas.
    issues = _validate_function_names(changed, files)

    # Regla 2: Cada Function declara solo imports y funciones exportadas.
    issues.extend(_validate_function_declarations(root, files))

    # Regla 3: Las Functions deben ubicarse en el ancestro común apropiado.
    issues.extend(_validate_function_scopes(root, changed))
    return issues

def _validate_function_names(changed, files):
    return check_suffix(files, ".function.ts", "functions") + no_legacy_root(changed, "functions")

def _validate_function_declarations(root, files):
    return ast_check(root, "declarations", [f for f in files if f.endswith(".function.ts")])

def _validate_function_scopes(root, changed):
    return validate_resource_scopes(root, changed, "functions")
