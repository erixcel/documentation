"""Secciones de una misma página sin rutas ni subpáginas."""
from analyzers.ast import ast_check

def validate_layouts(root, changed):
    if not any(name.startswith("src/app/pages/") for name in changed):
        return []
    issues = []
    views = []
    layouts = [p for p in (root / "src/app/pages").rglob("layout") if p.is_dir() and not p.is_symlink()]
    for folder in layouts:
        # Regla 1: Ningún layout puede contener una carpeta pages/.
        issues.extend(_validate_layout_no_pages(root, folder))

        # Regla 2: Cada sección layout contiene <nombre>.ts y <nombre>.html.
        for section in folder.iterdir():
            if section.is_dir() and section.name != "pages":
                issues.extend(_validate_layout_section_pair(root, section))
                if (section / (section.name + ".ts")).is_file():
                    views.append((section / (section.name + ".ts")).relative_to(root).as_posix())

        # Regla 3: Las vistas TSX, rutas y archivos de página no pertenecen al layout.
        issues.extend(_validate_layout_no_routes(root, folder))

    # Regla 4: Los componentes del layout no contienen declaraciones type/interface propias.
    issues.extend(_validate_layout_contracts(root, views))
    return issues

def _validate_layout_no_pages(root, folder):
    return [str(path.relative_to(root)) + ": [layout-pages] un layout nunca puede contener pages/."
            for path in folder.rglob("pages") if path.is_dir()]

def _validate_layout_section_pair(root, section):
    issues = []
    for name in (section.name + ".ts", section.name + ".html"):
        if not (section / name).is_file():
            issues.append(str(section.relative_to(root)) + ": [layout-pair] falta " + name + ".")
    return issues

def _validate_layout_no_routes(root, folder):
    return [str(path.relative_to(root)) + ": [layout-routes] usa pages/ para rutas; layout/ solo secciones internas."
            for path in folder.rglob("*") if path.is_file() and path.name.endswith((".routes.ts", ".page.tsx", ".layout.tsx"))]

def _validate_layout_contracts(root, views):
    return ast_check(root, "declarations", views)
