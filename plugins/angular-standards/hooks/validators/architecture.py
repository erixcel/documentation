"""Reglas de arquitectura Angular (app root y árbol único)."""
from common.discovery import changed_in

def validate_architecture(root, changed):
    errors = []

    # Regla 1: Pantallas en src/app/pages/, nunca en src/pages/ o src/modules/.
    errors.extend(_validate_architecture_forbidden_paths(changed))

    # Regla 2: Rutas de Angular únicamente en src/app/app.routes.ts.
    errors.extend(_validate_architecture_routes(changed))

    # Regla 3: app.ts, app.html y app.routes.ts forman la raíz.
    errors.extend(_validate_architecture_app_root(root, changed))

    # Regla 4: Evitar content/ en vez de pages/ para pantallas con ruta propia.
    errors.extend(_validate_architecture_page_sections(changed))
    return errors

def _validate_architecture_forbidden_paths(changed):
    return [name + ": usa src/app/pages/ para pantallas y src/app/components/ para piezas compartidas."
            for name in sorted(changed) if name.startswith(("src/pages/", "src/modules/")) and not name.endswith("/")]

def _validate_architecture_routes(changed):
    return [name + ": registra las rutas únicamente en src/app/app.routes.ts."
            for name in sorted(changed) if name.endswith(".routes.ts") and name != "src/app/app.routes.ts"]

def _validate_architecture_app_root(root, changed):
    if not any(name.startswith(("src/app/pages/", "src/app/components/")) or name in
               ("src/app/app.ts", "src/app/app.html") for name in changed):
        return []
    if not ((root / "src/app/pages").exists() or (root / "src/app/components").exists()):
        return []
    return [name + ": falta en la estructura Angular."
            for name in ("src/app/app.ts", "src/app/app.html", "src/app/app.routes.ts")
            if not (root / name).is_file()]

def _validate_architecture_page_sections(changed):
    issues = []
    for name in sorted(changed):
        if not name.startswith("src/app/pages/"):
            continue
        segments = name.split("/")
        if "content" in segments[4:-1]:
            issues.append(name + ": usa pages/ para pantallas con ruta, layout/ para secciones internas.")
    return issues
