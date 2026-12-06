"""Valida cada página Angular como pareja <nombre>.ts + <nombre>.html."""
import re
from common.discovery import files_in, source
from analyzers.ast import ast_check

def validate_pages(root, changed):
    issues = []
    bases = page_roots(root, changed)
    for rel in bases:
        folder = root / rel
        stem = folder.name

        # Regla 1: Cada página tiene exactamente el archivo <nombre>.ts.
        issues.extend(_validate_page_component(folder, rel, stem))

        # Regla 2: Cada página tiene su plantilla <nombre>.html.
        issues.extend(_validate_page_template(folder, rel, stem))

        # Regla 3: Las áreas raíz deben empezar por admin- o public-.
        issues.extend(_validate_page_prefix(rel))

        # Regla 4: Un área admin necesita router-outlet dentro de su plantilla.
        issues.extend(_validate_page_router_outlet(root, rel, stem))

        # Regla 5: No se colocan páginas hijas sueltas directamente en pages/.
        issues.extend(_validate_page_children(folder, rel))

    # Regla 6: Componentes de página no declaran types o interfaces adicionales.
    views = [rel + "/" + (root / rel).name + ".ts" for rel in bases]
    issues.extend(_validate_page_declarations(root, views))
    return issues

def page_roots(root, changed):
    paths = set()
    for name in changed:
        # Ignorar marcadores de directorio ('src/app/pages/' y '.../pages/').
        parts = name.rstrip("/").split("/")
        if len(parts) < 4 or parts[:3] != ["src", "app", "pages"] or not parts[3]:
            continue
        paths.add("/".join(parts[:4]))
        for i in range(4, len(parts)-1):
            if parts[i] == "pages" and parts[i+1]:
                paths.add("/".join(parts[:i+2]))
    return sorted(p for p in paths if (root / p).is_dir())

def _validate_page_component(folder, rel, stem):
    return [rel + "/" + stem + ".ts: falta el componente de la página."] if not (folder / (stem + ".ts")).is_file() else []

def _validate_page_template(folder, rel, stem):
    return [rel + "/" + stem + ".html: falta la plantilla de la página."] if not (folder / (stem + ".html")).is_file() else []

def _validate_page_prefix(rel):
    if len(rel.split("/")) == 4 and not re.fullmatch(r"(?:admin|public)-[a-z0-9][a-z0-9-]*", rel.split("/")[-1]):
        return [rel + ": usa el prefijo admin- o public- según el alcance de la funcionalidad."]
    return []

def _validate_page_router_outlet(root, rel, stem):
    if len(rel.split("/")) != 4 or not stem.startswith("admin-"):
        return []
    template = rel + "/" + stem + ".html"
    if not (root / template).is_file():
        return []
    markup = re.sub(r"<!--[\s\S]*?-->", "", source(root, template))
    return [template + ": incluye un router-outlet para pantallas hijas."] if not re.search(r"<router-outlet(?:\s|/?>)", markup, re.I) else []

def _validate_page_children(folder, rel):
    children = folder / "pages"
    if not children.is_dir():
        return []
    return [rel + "/pages/" + child.name + ": una subpágina requiere carpeta propia."
            for child in children.iterdir() if child.is_file() and child.suffix in (".ts", ".html")]

def _validate_page_declarations(root, views):
    return ast_check(root, "declarations", [file for file in views if (root / file).is_file()])
