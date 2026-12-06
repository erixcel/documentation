"""Guards de Angular permiten CanActivateFn o clase, sin contratos integrados."""
from analyzers.ast import ast_check
from analyzers.imports import validate_resource_scopes
from validators.resources import resource_files, check_suffix

def validate_guards(root, changed):
    files = resource_files(root, changed, "guards")

    # Regla 1: Los guards terminan en *.guard.ts.
    issues = _validate_guard_names(files)

    # Regla 2: Sus types e interfaces deben vivir en interfaces/.
    issues.extend(_validate_guard_declarations(root, files))

    # Regla 3: Los guards privados no pueden importarse desde otra página.
    issues.extend(_validate_guard_scopes(root, changed))
    return issues

def _validate_guard_names(files):
    return check_suffix(files, ".guard.ts", "guards")

def _validate_guard_declarations(root, files):
    return ast_check(root, "declarations", [f for f in files if f.endswith(".guard.ts")])

def _validate_guard_scopes(root, changed):
    return validate_resource_scopes(root, changed, "guards")
