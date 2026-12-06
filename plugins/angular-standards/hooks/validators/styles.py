"""Configuración de estilos globales Tailwind de Erixcel Angular."""
import re
from common.discovery import source

def validate_styles(root, changed):
    if not any(name.endswith(".css") for name in changed):
        return []
    issues = []

    # Regla 1: src/styles.css es el archivo global de estilos Angular.
    issues.extend(_validate_styles_global_exists(root))

    # Regla 2: Los estilos globales deben incorporar Tailwind.
    issues.extend(_validate_styles_tailwind(root))

    # Regla 3: Nunca declarar secretos ni endpoints en estilos CSS.
    issues.extend(_validate_styles_no_embedded_secrets(root))
    return issues

def _validate_styles_global_exists(root):
    return ["src/styles.css: falta la hoja global Angular."] if not (root / "src/styles.css").is_file() else []

def _validate_styles_tailwind(root):
    if not (root / "src/styles.css").is_file():
        return []
    data = source(root, "src/styles.css")
    return ["src/styles.css: incorpora Tailwind desde la hoja global."] if not re.search(r"@import\s*['\"]tailwindcss['\"]|@tailwind\s+base", data) else []

def _validate_styles_no_embedded_secrets(root):
    if not (root / "src/styles.css").is_file():
        return []
    return ["src/styles.css: evita incluir credenciales en CSS."] if re.search(r"(?:sk_live_|-----BEGIN PRIVATE KEY-----)", source(root, "src/styles.css")) else []
