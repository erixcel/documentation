"""Control de flujo moderno y tipos concretos mediante AST de Angular."""
from analyzers.ast import ast_check
from common.discovery import files_in

def validate_templates(root, changed):
    paths = files_in(root, changed, (".ts", ".html"))
    # Una sola pasada del compilador Angular; las reglas se reportan por separado.
    findings = ast_check(root, "templates", paths)

    # Regla 1: Reemplazar *ngIf y *ngFor por @if y @for.
    issues = _validate_template_control_flow(findings)

    # Regla 2: No usar any en TypeScript propio (API generada exceptuada).
    issues.extend(_validate_template_any_types(findings))
    return issues

def _validate_template_control_flow(findings):
    return [item for item in findings if "usa @if" in item or "usa @for" in item or "Angular AST:" in item]

def _validate_template_any_types(findings):
    return [item for item in findings if item not in _validate_template_control_flow(findings)]
