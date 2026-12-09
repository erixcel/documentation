"""Contratos Controller <-> Service y Functions por bloques de Erixcel NestJS."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1] / "hooks"
sys.path.insert(0, str(HOOKS))
from validators.service import validate_service
from validators.types import validate_types
from validators.functions import validate_function


CONTROLLER = """@Controller('orders')
export class OrderController {
  constructor(private readonly orderService: OrderService) {}
  @Get('list')
  @ApiOperation({ summary: 'List orders' })
  @ApiResponse({ status: 200 })
  @ApiResponse({ status: 400 })
  @TraceNode({ name: 'list', type: 'controller' })
  list() { return this.orderService.list(); }
  @Post('create')
  @ApiOperation({ summary: 'Create order' })
  @ApiResponse({ status: 200 })
  @ApiResponse({ status: 400 })
  @TraceNode({ name: 'create', type: 'controller' })
  create() { return this.orderService.create(); }
}
"""

SERVICE = """import { Injectable } from '@nestjs/common';
import { OrderFunction } from './functions/order.function';
import type { OrderResult } from './types/order-result.type';
@Injectable()
export class OrderService {
  constructor(private readonly orderQuery: OrderQuery) {}
  async list(): Promise<OrderResult[]> {
    let response: OrderResult[] = [];

    // 1. Consultar pedidos
    const rows = await this.orderQuery.findAll();

    // 2. Preparar el resultado
    response = OrderFunction.normalize(rows);
    return response;
  }
  async create(): Promise<OrderResult> {
    let response: OrderResult = { id: '' };

    // 1. Crear registro
    response = await this.orderQuery.insert();
    return response;
  }
}
"""

FUNCTION = """import { TraceNode } from '@erixcel/traceflow';
export class OrderFunction {
  @TraceNode({ name: 'Normalize rows', type: 'method' })
  static normalize(rows: unknown[]): unknown[] {
    return rows.map(row => row);
  }
}
"""


class ServiceBlockRulesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.module = self.repo / "src/modules/order"
        self.module.mkdir(parents=True)
        self.service = self.put("order.service.ts", SERVICE)
        self.controller = self.put("order.controller.ts", CONTROLLER)

    def put(self, relative, code):
        file = self.module / relative
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(code, encoding="utf-8")
        return file

    def test_matching_endpoints_and_static_function_blocks_pass(self):
        self.assertEqual(validate_service(self.service), [])
        fn = self.put("functions/order.function.ts", FUNCTION)
        self.assertEqual(validate_function(fn), [])

    def test_extra_private_or_public_service_methods_are_rejected(self):
        bad = SERVICE.replace("  async create(): Promise<OrderResult> {",
            "  private calculate() { return 2; }\n  async extra() { return 1; }\n  async create() {")
        self.put("order.service.ts", bad)
        issues = validate_service(self.service)
        self.assertTrue(any("[service-endpoints]" in x and "calculate" in x for x in issues), issues)
        self.assertTrue(any("[service-endpoints]" in x and "extra" in x for x in issues), issues)

    def test_missing_controller_endpoint_method_is_rejected(self):
        self.put("order.service.ts", SERVICE[:SERVICE.index("  async create():")] + "}\n")
        self.assertTrue(any("[service-endpoints]" in x and "create" in x for x in validate_service(self.service)))

    def test_controller_delegation_method_name_must_match_handler(self):
        self.put("order.controller.ts", CONTROLLER.replace(
            "this.orderService.list()", "this.orderService.findAll()"))
        errors = validate_service(self.service)
        self.assertTrue(any("delega a findAll" in x for x in errors), errors)

    def test_service_business_branches_and_array_transformations_move_to_static_blocks(self):
        bad = SERVICE.replace(
            "    response = OrderFunction.normalize(rows);",
            "    if (!rows.length) return [];\n    response = rows.map(row => row);")
        self.put("order.service.ts", bad)
        errors = validate_service(self.service)
        self.assertTrue(any("[service-blocks]" in x and "map" in x for x in errors), errors)

    def test_comments_strings_and_query_coordination_remain_permitted(self):
        src = SERVICE.replace("const rows = await", "// if (x) { array.map(x); }\n    const note = 'try, if, map';\n    const rows = await")
        self.put("order.service.ts", src)
        self.assertEqual(validate_service(self.service), [])

    def test_service_only_module_without_controller_remains_legal(self):
        self.controller.unlink()
        self.put("order.service.ts", SERVICE + "\n// Provider sin endpoint HTTP\n")
        self.assertEqual(validate_service(self.service), [])

    def test_types_folder_accepts_internal_contracts_and_rejects_other_code(self):
        valid = self.put("types/order-result.type.ts",
            "import type { User } from '../dto/user.dto';\n"
            "export type OrderState = 'new' | 'done';\n"
            "export interface OrderResult { id: string; owner: User; }\n")
        self.assertEqual(validate_types(valid), [])
        invalid = self.put("types/order.ts", "export const X = 2;\nexport interface Order {}")
        errors = validate_types(invalid)
        self.assertTrue(any("[type-name]" in e for e in errors), errors)
        self.assertTrue(any("[type-only]" in e for e in errors), errors)

    def test_response_requires_explicit_type_and_mutable_declaration(self):
        bad = SERVICE.replace("let response: OrderResult[] = []", "const response = []")
        self.put("order.service.ts", bad)
        errors = validate_service(self.service)
        self.assertTrue(any("[service-response]" in e and "primera instrucción" in e for e in errors), errors)

    def test_response_must_be_final_return_not_direct_query_return(self):
        bad = SERVICE.replace("    return response;", "    return this.orderQuery.findAll();", 1)
        self.put("order.service.ts", bad)
        errors = validate_service(self.service)
        self.assertTrue(any("[service-response]" in e and "return response" in e for e in errors), errors)

    def test_numbered_stages_must_start_at_one_without_gaps(self):
        bad = SERVICE.replace("// 1. Consultar pedidos", "// 2. Consultar pedidos")
        self.put("order.service.ts", bad)
        errors = validate_service(self.service)
        self.assertTrue(any("[service-stages]" in e and "numeración" in e for e in errors), errors)

    def test_service_without_stage_comments_is_rejected(self):
        bad = SERVICE.replace("// 1. Consultar pedidos", "// Consultar pedidos")
        bad = bad.replace("// 2. Preparar el resultado", "// Preparar el resultado")
        self.put("order.service.ts", bad)
        self.assertTrue(any("[service-stages]" in e for e in validate_service(self.service)))

    def test_initial_response_must_be_used_by_a_stage(self):
        bad = SERVICE.replace("    response = OrderFunction.normalize(rows);",
                              "    OrderFunction.normalize(rows);")
        self.put("order.service.ts", bad)
        errors = validate_service(self.service)
        self.assertTrue(any("[service-response]" in e and "valor inicial" in e for e in errors), errors)

    def test_response_property_update_is_accepted(self):
        updated = SERVICE.replace(
            "    response = OrderFunction.normalize(rows);",
            "    response[0] = OrderFunction.normalize(rows)[0];")
        self.put("order.service.ts", updated)
        self.assertEqual(validate_service(self.service), [])

    def test_explicit_void_endpoint_can_omit_response(self):
        controller = CONTROLLER.replace("@Post('create')", "@Post('create')")
        self.put("order.controller.ts", controller)
        self.put("order.service.ts", SERVICE.replace(
            """  async create(): Promise<OrderResult> {
    let response: OrderResult = { id: '' };

    // 1. Crear registro
    response = await this.orderQuery.insert();
    return response;
  }""",
            """  async create(): Promise<void> {
    await this.orderQuery.insert();
  }"""
        ))
        self.assertEqual(validate_service(self.service), [])

    def test_response_return_uses_single_exit(self):
        bad = SERVICE.replace("    response = OrderFunction.normalize(rows);",
                              "    return response;\n    response = OrderFunction.normalize(rows);")
        self.put("order.service.ts", bad)
        self.assertTrue(any("retornos anticipados" in e for e in validate_service(self.service)))

    def test_new_hook_detects_types_and_service_after_only_controller_changes(self):
        self.put("order.service.ts", SERVICE)
        # El ciclo usa un backend NestJS reconocido por discovery.
        backend = self.repo / "backend"
        (backend / "src").mkdir(parents=True)
        (backend / "src/main.ts").write_text("void 0;\n")
        node = backend / "src/modules/order"
        node.mkdir(parents=True)
        for name in ("order.controller.ts", "order.service.ts"):
            (node / name).write_text((self.module / name).read_text())
        env = dict(os.environ, HOME=str(self.repo / "home"))

        def call(script, event):
            payload = {"cwd": str(self.repo), "session_id": "service-blocks",
                       "turn_id": "check", "hook_event_name": event}
            completed = subprocess.run(
                [sys.executable, str(HOOKS / script)],
                text=True, input=json.dumps(payload), capture_output=True,
                env=env, timeout=20)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            return json.loads(completed.stdout)

        self.assertEqual(call("detect-changes.py", "UserPromptSubmit"), {})
        code = CONTROLLER.replace("  @Post('create')", "  @Get('extra')\n  @Post('create')")
        code = code.replace("  @Post('create')", "  extra() { return this.orderService.extra(); }\n  @Post('create')")
        (node / "order.controller.ts").write_text(code)
        feedback = call("validate-service.py", "Stop")
        self.assertEqual(feedback.get("decision"), "block", feedback)
        self.assertIn("[service-endpoints]", feedback["reason"])

        self.assertEqual(call("detect-changes.py", "UserPromptSubmit"), {})
        typefile = node / "types/bad.ts"
        typefile.parent.mkdir()
        typefile.write_text("export const X = 1;\n")
        response = call("validate-type.py", "Stop")
        self.assertEqual(response.get("decision"), "block", response)
        self.assertIn("[type-name]", response["reason"])


if __name__ == "__main__":
    unittest.main()
