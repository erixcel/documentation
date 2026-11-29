"""Reglas para Query, JoinQuery y TransctQuery de Erixcel NestJS."""
import re
from analyzers.query_structure import tokens, validate_one_class


JOIN_RE = re.compile(r"\.\s*(?:leftJoin|rightJoin|innerJoin|fullJoin|crossJoin)\s*\(")
WRITE_RE = re.compile(r"\.\s*(?:insert|update|delete)\s*\(")
IMPORT_RE = re.compile(r'''(?m)^[ \t]*import\b[\s\S]*?\bfrom\s*['"]([^'"]+)['"]''')


def validate_query(path):
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return [f"No se pudo leer: {exc}"]

    code = re.sub(r"/\*[\s\S]*?\*/|(?m:^[ \t]*//[^\n]*)", "", source)
    modules = [match.group(1) for match in IMPORT_RE.finditer(code)]
    tables = sorted(set(module for module in modules if module.endswith((".table", ".table.ts", ".table.js"))))
    issues = []

    # Regla 1: Solo imports, decoradores y una clase Query por archivo.
    issues.extend(_validate_query_class(source))

    if path.name.endswith("-transct.db.ts"):
        pass  # La regla 5 valida las transacciones autónomas.
    elif path.name.endswith("-join.query.ts"):
        # Regla 2: Los archivos JoinQuery son de solo lectura.
        issues.extend(_validate_join_query_read_only(code))
    else:
        # Regla 3: Los archivos Query importan exactamente una tabla base.
        issues.extend(_validate_query_single_table(tables))

        # Regla 4: Los JOIN solo se permiten en -join.query.ts.
        issues.extend(_validate_query_no_joins(code))

    # Regla 5: Las transacciones viven exclusivamente en TransctQuery autónomas.
    issues.extend(_validate_transaction_query(path, source, modules))

    return issues


def _validate_query_class(source):
    return validate_one_class(source)


def _validate_join_query_read_only(code):
    issues = []
    for match in WRITE_RE.finditer(code):
        line = code.count("\n", 0, match.start()) + 1
        issues.append(f"Línea {line}: -join.query.ts es solo SELECT; no admite operaciones de escritura.")
    return issues


def _validate_query_single_table(tables):
    if len(tables) != 1:
        return [f".query.ts debe importar solo una tabla *.table (encontradas {len(tables)}): {', '.join(tables) or 'ninguna'}."]
    return []


def _validate_query_no_joins(code):
    issues = []
    for match in JOIN_RE.finditer(code):
        line = code.count("\n", 0, match.start()) + 1
        issues.append(f"Línea {line}: JOIN prohibido en .query.ts; utilice -join.query.ts o -transct.db.ts.")
    return issues


def _validate_transaction_query(path, source, modules):
    """Lexical checks for the documented native Drizzle transaction pattern."""
    items = tokens(source)
    words = [word for word, _ in items]
    issues = []
    suffix = "-transct.db.ts"
    if not path.name.endswith(suffix):
        if any(words[i:i+2] == [".", "transaction"] for i in range(len(words))) or "transaction" in words and any(m.endswith("connection.db") for m in modules):
            issues.append("Las transacciones deben declararse en -transct.db.ts, no en Queries CRUD/JOIN.")
        return issues

    base = path.name[:-len(suffix)]
    expected_class = "".join(part[:1].upper() + part[1:] for part in re.split(r"[-_]", base)) + "TransctQuery"
    if not any(words[i:i+2] == ["class", expected_class] for i in range(len(words))):
        issues.append(f"Declara la clase {expected_class} en -transct.db.ts.")
    if any(m.startswith("@queries/") or re.search(r"(?:\.query|-transct\.db)(?:\.[tj]s)?$", m) for m in modules):
        issues.append("TransctQuery no puede importar ni reutilizar otras Queries.")

    # Extract named import bindings, including aliases of the base table.
    pattern = re.compile(r'''import\s*\{([^}]*)\}\s*from\s*['"]([^'"]+)['"]''')
    base_names = set()
    clean = re.sub(r"/\*[\s\S]*?\*/|(?m:^[ \t]*//[^\n]*)", "", source)
    for match in pattern.finditer(clean):
        module = match.group(2).rsplit("/", 1)[-1]
        if module not in {base + ".table", base + ".table.ts", base + ".table.js"}:
            continue
        for binding in match.group(1).split(","):
            bits = binding.strip().split()
            if bits:
                base_names.add(bits[-1])
    if not base_names:
        issues.append(f"TransctQuery debe importar su tabla principal {base}.table.")

    # A canonical callback has a single parameter named tx and a block body.
    prefix = ["database", ".", "transaction", "(", "async", "(", "tx", ")", "=>", "{"]
    ranges = []
    for i in range(len(words)):
        if words[i:i+len(prefix)] != prefix:
            continue
        start = i + len(prefix) - 1
        depth = 1
        end = start + 1
        while end < len(words) and depth:
            depth += (words[end] == "{") - (words[end] == "}")
            end += 1
        if depth:
            continue
        ranges.append((start, end))
        if not any(
            words[j] in {"from", "insert", "update", "delete"}
            and words[j+1] == "(" and words[j+2] in base_names
            for j in range(start, end - 2)
        ):
            issues.append(f"Línea {items[i][1]}: la transacción debe operar sobre la tabla principal {base}.")
    if not ranges:
        issues.append("Usa database.transaction(async (tx) => { ... }) en -transct.db.ts.")

    operations = {"select", "selectDistinct", "selectDistinctOn", "insert", "update", "delete", "execute", "query", "$with", "with"}
    for i in range(len(words) - 2):
        receiver, dot, method = words[i:i+3]
        if dot != ".":
            continue
        inside = any(start < i < end for start, end in ranges)
        if receiver == "database" and method != "transaction":
            issues.append(f"Línea {items[i][1]}: ejecuta las consultas mediante tx, no database.")
        if receiver == "tx" and not inside:
            issues.append(f"Línea {items[i][1]}: tx solo se utiliza dentro del callback transaccional.")
        if method in operations and receiver not in {"tx", "database"} and not inside:
            issues.append(f"Línea {items[i][1]}: las operaciones SQL deben estar dentro de la transacción.")
        if receiver == "database" and method == "transaction" and words[i:i+len(prefix)] != prefix:
            issues.append(f"Línea {items[i][1]}: usa el callback transaccional canónico con tx.")
    return issues
