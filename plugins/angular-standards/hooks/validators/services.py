"""Services Angular con una sola clase Injectable y API encapsulada."""
from analyzers.ast import ast_check
from analyzers.imports import validate_resource_scopes
from common.discovery import files_in
from validators.resources import resource_files, check_suffix

def validate_services(root, changed):
    files = resource_files(root, changed, "services")

    # Regla 1: Servicios tradicionales terminan *.service.ts; providers en *.provider.ts.
    issues = _validate_service_names(files)

    # Regla 2: Una única clase @Injectable, sin types, const o interfaces externas.
    issues.extend(_validate_service_declarations(root, files))

    # Regla 3: Los componentes consumen API mediante Services de su ámbito.
    issues.extend(_validate_service_api_access(root, changed))

    # Regla 4: Ningún Service privado de página se importa desde otra página.
    issues.extend(_validate_service_scopes(root, changed))
    return issues

def _validate_service_names(files):
    return check_suffix([f for f in files if not f.endswith(".provider.ts")], ".service.ts", "services")

def _validate_service_declarations(root, files):
    return ast_check(root, "declarations", [f for f in files if f.endswith(".service.ts")])

def _validate_service_api_access(root, changed):
    return ast_check(root, "services", files_in(root, changed))

def _validate_service_scopes(root, changed):
    return validate_resource_scopes(root, changed, "services")
