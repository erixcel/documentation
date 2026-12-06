"""Control de flujo Angular moderno y tipos concretos vía compiler + TS AST."""
from analyzers.ast import ast_check
from common.discovery import files_in

def validate_templates(root, changed):
    files = files_in(root, changed, (".ts", ".html"))
    # Regla 1: La sintaxis Angular antigua *ngIf y *ngFor debe sustituirse por @if/@for.
    issues = _validate_template_control_flow(root, files)

    # Regla 2: No utilizar any en TS propio (excluyendo API autogenerada).
    issues.extend(_validate_template_any_types(root, files))
    return issues

def _validate_template_control_flow(root, files):
    # Un análisis AST combinado revisa ambos aspectos sin duplicar diagnósticos.
    return ast_check(root, "templates", files)

def _validate_template_any_types(root, files):
    # Se ejecuta en la misma pasada de _validate_template_control_flow.
    return []
