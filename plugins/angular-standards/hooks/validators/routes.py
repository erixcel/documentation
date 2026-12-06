"""Rutas Angular centralizadas y helpers de URL con sufijo .route.ts."""
from common.discovery import files_in, source

def validate_routes(root, changed):
    issues = []

    # Regla 1: Las rutas navegables se concentran en app.routes.ts.
    issues.extend(_validate_route_single_registry(changed))

    # Regla 2: Los helpers de src/routes/ terminan en *.route.ts.
    issues.extend(_validate_route_helper_names(root, changed))

    # Regla 3: El árbol de rutas usa Router de Angular, no React Router.
    issues.extend(_validate_route_angular_router(root, changed))
    return issues

def _validate_route_single_registry(changed):
    return [name + ": [routes] registra las rutas de páginas en src/app/app.routes.ts."
            for name in sorted(changed) if name.endswith(".routes.ts") and name != "src/app/app.routes.ts"]

def _validate_route_helper_names(root, changed):
    return [name + ": [route-suffix] los helpers de src/routes/ usan *.route.ts."
            for name in files_in(root, changed) if name.startswith("src/routes/") and not name.endswith(".route.ts")]

def _validate_route_angular_router(root, changed):
    if "src/app/app.routes.ts" not in changed or not (root / "src/app/app.routes.ts").is_file():
        return []
    code = source(root, "src/app/app.routes.ts")
    return ["src/app/app.routes.ts: [routes-framework] utiliza Routes de @angular/router."] if "react-router" in code else []
