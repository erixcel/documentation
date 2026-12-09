"""Reglas independientes para archivos *.service.ts de NestJS."""
import re
from analyzers.query_structure import tokens, validate_one_class
from validators._helpers import named_class, read, class_methods


def validate_service(path):
    source, errors = read(path)
    if errors:
        return errors

    # Regla 1: Nombre de clase Service y decorador @Injectable correctos.
    errors.extend(_validate_service_class(source, path))

    # Regla 2: Solo imports, decoradores y una clase Service a nivel superior.
    errors.extend(_validate_service_top_level(source))

    # Regla 3: No declarar type/interface/enum en el archivo Service.
    errors.extend(_validate_service_local_contracts(source))

    # Regla 4: La única clase Service debe estar exportada.
    errors.extend(_validate_service_export(source))

    # Regla 5: Los Services acceden a datos mediante Queries, no Drizzle directo.
    errors.extend(_validate_service_database_imports(source))

    # Regla 6: No ejecutar operaciones de base de datos directamente.
    errors.extend(_validate_service_database_calls(source))

    # Regla 7: Decoradores de rutas HTTP solo en Controllers.
    errors.extend(_validate_service_http_routes(source))

    # Regla 8: Los métodos del Service coinciden con los endpoints del Controller hermano.
    errors.extend(_validate_service_endpoint_parity(path, source))

    # Regla 9: La lógica por bloques vive en Functions estáticas, no en el Service.
    errors.extend(_validate_service_blocks(path, source))

    return errors


def _validate_service_class(source, path):
    return named_class(source, path, ".service.ts", "Service", "Injectable")


def _validate_service_top_level(source):
    return validate_one_class(source, file_type="service")


def _validate_service_local_contracts(source):
    """Reject type/interface/enum declarations even if nested in service methods.

    Preserve type annotations, generic usages, 'type' object keys, and import type.
    """
    items = tokens(source)
    errors = []
    for i, (word, line) in enumerate(items):
        if word not in ("type", "interface", "enum"):
            continue
        after_name = items[i + 2][0] if i + 2 < len(items) else ""
        name = items[i + 1][0] if i + 1 < len(items) else ""
        if not re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*", name):
            continue
        is_declaration = (
            word == "type" and after_name in ("=", "<")
            or word == "interface" and after_name in ("{", "<", "extends")
            or word == "enum" and after_name == "{"
        )
        if is_declaration:
            errors.append(
                f"Línea {line}: [service-no-types] declaración {word} {name} "
                "no permitida en *.service.ts; mueve los contratos fuera del Service."
            )
    return errors


def _validate_service_export(source):
    if not _service_has_exported_class(source):
        return [
            "[service-single-class] Exporta exactamente una clase "
            "<Nombre>Service con export class (o export default class)."
        ]
    return []


def _service_has_exported_class(source):
    """Check exports at module scope, ignoring strings, comments and method bodies."""
    items = tokens(source)
    braces = 0
    for i, (value, _) in enumerate(items):
        if braces == 0 and value == "export":
            j = i + 1
            if j < len(items) and items[j][0] == "default":
                j += 1
            if j < len(items) and items[j][0] == "class":
                return True
        if value == "{":
            braces += 1
        elif value == "}":
            braces = max(0, braces - 1)
    return False


def _validate_service_database_imports(source):
    imports = re.findall(r"\bfrom\s*['\"]([^'\"]+)['\"]", source)
    if any(path.startswith("@db/") or "drizzle-orm" in path for path in imports):
        return ["El Service debe acceder a datos mediante Queries, no mediante Drizzle o tablas."]
    return []


def _validate_service_database_calls(source):
    if re.search(r"\b(?:database|db)\s*\.\s*(?:select|insert|update|delete)\s*\(", source):
        return ["El Service no debe ejecutar consultas Drizzle directamente."]
    if re.search(r"\b(?:this\s*\.\s*\w+|database|db)\s*\.\s*transaction\s*\(", source):
        return ["El Service no abre transacciones: invoca un método de la TransctQuery correspondiente."]
    return []


def _validate_service_http_routes(source):
    if re.search(r"@(?:Controller|Get|Post|Patch|Delete)\s*\(", source):
        return ["Las rutas HTTP corresponden al Controller, no al Service."]
    return []


HTTP_ROUTES = {"Get", "Post", "Put", "Patch", "Delete", "Options", "Head", "All"}


def _service_endpoint_contract(path):
    """Solo en módulos que tienen un Controller hermano con el mismo nombre base.

    Controllers y Services son opcionales e independientes en módulos contenedores.
    """
    sibling = path.with_name(path.name.replace(".service.ts", ".controller.ts"))
    if not sibling.is_file():
        return None
    controller, issues = read(sibling)
    if issues:
        return None
    return {
        name: (body, line)
        for name, decorators, body, line in class_methods(controller)
        if HTTP_ROUTES.intersection(decorators)
    }


def _validate_service_endpoint_parity(path, source):
    expected = _service_endpoint_contract(path)
    if expected is None:
        return []

    implemented = {
        name for name, _decorators, _body, _line in class_methods(source)
    }
    allowed = set(expected)
    errors = []
    missing = sorted(allowed - implemented)
    extra = sorted(implemented - allowed)
    if missing:
        errors.append(
            "[service-endpoints] Faltan métodos del Controller hermano: "
            + ", ".join(missing) + ". Usa los mismos nombres de endpoint."
        )
    if extra:
        errors.append(
            "[service-endpoints] Métodos que no corresponden a endpoints del "
            "Controller hermano: " + ", ".join(extra)
            + ". Extrae helpers privados y lógica reutilizable a "
              "functions/*.function.ts con métodos static; preserva dependencias."
        )

    # No basta con tener la misma firma: el endpoint debe invocar
    # exactamente el método homónimo de su Service (no otro método).
    for name, (body, line) in expected.items():
        flat = " ".join(body)
        call = re.search(
            r"\bthis\s*\.\s*\w*[Ss]ervice\s*\.\s*(\w+)\s*\(",
            flat,
        )
        if call and call.group(1) != name:
            errors.append(
                f"[service-endpoints] Controller línea {line} ({name}) "
                f"delega a {call.group(1)}; usa el mismo nombre {name} "
                "en Controller y Service."
            )
    return errors


def _validate_service_blocks(path, source):
    # Los servicios sin Controller pueden funcionar como providers internos;
    # la convención endpoint -> Service solo aplica a pares de HTTP.
    if _service_endpoint_contract(path) is None:
        return []

    errors = []
    for name, _decorators, body, line in class_methods(source):
        # Las consultas a Query, las llamadas a otras dependencias inyectadas,
        # el await y la coordinación de resultados siguen permitidos.
        # Las ramas y transformaciones representan lógica de negocio que
        # debe extraerse a un bloque estático <Nombre>Function.metodo(...).
        decisions = {
            word for word in body
            if word in {"if", "else", "for", "while", "switch", "case", "try", "catch", "throw"}
        }
        transformations = {
            body[i + 1] for i, word in enumerate(body[:-2])
            if word == "." and body[i + 1] in {"map", "filter", "reduce", "sort", "flatMap"}
            and body[i + 2] == "("
        }
        if decisions or transformations:
            issues = ", ".join(sorted(decisions | transformations))
            errors.append(
                f"Línea {line} ({name}): [service-blocks] lógica "
                f"({issues}) en Service. Extrae validación, transformación "
                "o manejo de errores a funciones estáticas agrupadas en "
                "functions/*.function.ts; deja aquí solo la coordinación "
                "de Queries, Functions y resultados."
            )
    return errors
