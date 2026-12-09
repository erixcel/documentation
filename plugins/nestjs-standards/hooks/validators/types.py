"""Reglas para contratos internos de NestJS: types/*.type.ts."""
import re
from analyzers.query_structure import tokens
from validators._helpers import read


def validate_types(path):
    source, errors = read(path)
    if errors:
        return errors

    # Regla 1: Los contratos internos usan kebab-case y sufijo .type.ts.
    errors.extend(_validate_types_filename(path))

    # Regla 2: Un archivo de tipos define al menos un type o interface.
    errors.extend(_validate_types_declarations(source))

    # Regla 3: Solo imports y tipos; sin lógica, clases, constantes o enums.
    errors.extend(_validate_types_no_executable_code(source))

    return errors


def _validate_types_filename(path):
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\.type\.ts", path.name):
        return [f"[type-name] Usa kebab-case con sufijo *.type.ts en types/: {path.name}."]
    return []


def _module_scope(items):
    """Tokens al nivel superior; respeta objetos y genéricos de un contrato."""
    depth = 0
    result = []
    for i, (word, line) in enumerate(items):
        if depth == 0:
            result.append((i, word, line))
        if word == "{":
            depth += 1
        elif word == "}":
            depth = max(0, depth - 1)
    return result


def _validate_types_declarations(source):
    items = tokens(source)
    scope = _module_scope(items)
    names = []
    for i, value, _line in scope:
        if value in {"type", "interface"} and i + 2 < len(items):
            if items[i + 2][0] in {"=", "{", "<", "extends"}:
                names.append(items[i + 1][0])
    if not names:
        return ["[type-declaration] Un archivo *.type.ts debe declarar type o interface."]
    return []


def _validate_types_no_executable_code(source):
    items = tokens(source)
    errors = []
    for _i, word, line in _module_scope(items):
        if word in {"class", "function", "const", "let", "var", "enum", "namespace"}:
            errors.append(
                f"Línea {line}: [type-only] {word} no pertenece a types/*.type.ts; "
                "aquí solo imports y declaraciones type/interface."
            )
    return errors
