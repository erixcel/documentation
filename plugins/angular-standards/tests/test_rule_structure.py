"""Pruebas estructurales: un script Python por Hook y una función por regla."""
import ast
import json
import re
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
HOOKS = PLUGIN / "hooks"
RULES = {
    "architecture": 4,
    "pages": 6,
    "layouts": 4,
    "components": 3,
    "services": 4,
    "functions": 3,
    "interfaces": 3,
    "enums": 3,
    "guards": 3,
    "routes": 3,
    "templates": 2,
    "styles": 3,
}

class AngularRuleStructureTests(unittest.TestCase):
    def test_one_python_root_script_per_registered_hook(self):
        manifest = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        commands = [
            item["command"]
            for groups in manifest["hooks"].values()
            for group in groups
            for item in group["hooks"]
        ]
        registered = []
        for command in commands:
            match = re.search(r"/hooks/([\w-]+\.py)", command)
            self.assertIsNotNone(match, command)
            registered.append(match.group(1))
        actual = {p.name for p in HOOKS.glob("*.py")}
        self.assertEqual(len(registered), 13)
        self.assertEqual(set(registered), actual)
        self.assertEqual(len(actual), 13)
        self.assertEqual({p.name for p in HOOKS.iterdir() if p.is_file()}, actual | {"hooks.json"})

    def test_each_validator_has_numbered_independent_rules(self):
        for kind, expected in RULES.items():
            with self.subTest(kind=kind):
                path = HOOKS / "validators" / (kind + ".py")
                source = path.read_text(encoding="utf-8")
                tree = ast.parse(source)
                functions = [x for x in tree.body if isinstance(x, ast.FunctionDef)]
                self.assertEqual(functions[0].name, "validate_" + kind)
                numbered = [int(n) for n in re.findall(r"# Regla (\d+):", source)]
                self.assertEqual(numbered, list(range(1, expected+1)))
                helpers = {fn.name for fn in functions[1:] if fn.name.startswith("_validate_")}
                self.assertGreaterEqual(len(helpers), 2)
                self.assertTrue(helpers & {
                    node.func.id for node in ast.walk(functions[0])
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                })

    def test_code_analyzers_keep_angular_compiler_and_typescript(self):
        source = (HOOKS / "analyzers/typescript-ast.mjs").read_text(encoding="utf-8")
        legacy = (HOOKS / "analyzers/angular-code.mjs").read_text(encoding="utf-8")
        self.assertIn("require('typescript')", source)
        self.assertIn("validateTemplates", source)
        self.assertIn("@angular/compiler", legacy)
        self.assertIn("ts.isInterfaceDeclaration", source)
        self.assertIn("ts.isTypeAliasDeclaration", source)

if __name__ == "__main__":
    unittest.main()
