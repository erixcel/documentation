"""La única clase Service de un módulo vive junto a su Module y Controller."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1] / "hooks"
sys.path.insert(0, str(HOOKS))

from validators.module import validate_module
from validators.service import validate_service


def module_text(name):
    return f"@Module({{}})\nexport class {name}Module {{}}\n"


def service_text(name):
    return (f"import {{ Injectable }} from '@nestjs/common';\n"
            f"@Injectable()\nexport class {name}Service {{}}\n")


class ModuleServicePlacementTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.backend = self.root / "backend"
        self.module = self.backend / "src/modules/pyme-meeting"
        self.module.mkdir(parents=True)
        (self.backend / "src/main.ts").write_text("void 0;\n")
        self.write("pyme-meeting.module.ts", module_text("PymeMeeting"))
        self.write("pyme-meeting.service.ts", service_text("PymeMeeting"))
        self.write("pyme-meeting.controller.ts", "export class PymeMeetingController {}\n")
        self.env = dict(os.environ, HOME=str(self.root / "home"))
        self.session = "no-nested-services"

    def write(self, relative, content):
        path = self.module / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def run_hook(self, script, event):
        payload = {
            "cwd": str(self.backend),
            "session_id": self.session,
            "turn_id": "turn-1",
            "hook_event_name": event,
        }
        run = subprocess.run(
            [sys.executable, str(HOOKS / script)],
            input=json.dumps(payload), text=True, capture_output=True,
            env=self.env, timeout=20,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_base_trio_and_atomic_function_are_valid(self):
        self.write(
            "functions/consultant-fee.function.ts",
            "import { TraceNode } from '@erixcel/traceflow';\n"
            "export class ConsultantFeeFunction {\n"
            "  @TraceNode({ name: 'fee.calculate', type: 'method' })\n"
            "  static calculate(value: number): number { return value; }\n"
            "}\n",
        )
        self.assertEqual(validate_module(self.module / "pyme-meeting.module.ts"), [])
        self.assertEqual(validate_service(self.module / "pyme-meeting.service.ts"), [])

    def test_services_folder_rejected_even_if_empty(self):
        (self.module / "services").mkdir()
        errors = validate_module(self.module / "pyme-meeting.module.ts")
        self.assertTrue(any("[module-no-services]" in e and "services/" in e for e in errors), errors)

    def test_nested_services_are_rejected_by_module_and_service_validators(self):
        extra = self.write(
            "services/hubsme-deposit-to-consultant.service.ts",
            service_text("HubsmeDepositToConsultant"),
        )
        self.write("services/pyme-meeting-coordination.service.ts", service_text("PymeMeetingCoordination"))
        module_issues = validate_module(self.module / "pyme-meeting.module.ts")
        service_issues = validate_service(extra)
        self.assertTrue(any("[module-no-services]" in e and "services/" in e for e in module_issues), module_issues)
        self.assertTrue(any("[service-placement]" in e for e in service_issues), service_issues)

    def test_other_nested_service_outside_services_folder_is_rejected(self):
        extra = self.write("functions/wrong.service.ts", service_text("Wrong"))
        module_issues = validate_module(self.module / "pyme-meeting.module.ts")
        self.assertTrue(any("[module-no-services]" in e and "wrong.service.ts" in e for e in module_issues), module_issues)
        self.assertTrue(any("[service-placement]" in e for e in validate_service(extra)))

    def test_real_child_module_may_have_own_root_service(self):
        nested = self.write("modules/notification/notification.module.ts", module_text("Notification"))
        own = self.write("modules/notification/notification.service.ts", service_text("Notification"))
        self.assertEqual(validate_module(self.module / "pyme-meeting.module.ts"), [])
        self.assertEqual(validate_module(nested), [])
        self.assertEqual(validate_service(own), [])

    def test_named_services_submodule_is_not_confused_with_services_folder(self):
        nested = self.write("modules/services/services.module.ts", module_text("Services"))
        own = self.write("modules/services/services.service.ts", service_text("Services"))
        self.assertEqual(validate_module(self.module / "pyme-meeting.module.ts"), [])
        self.assertEqual(validate_module(nested), [])
        self.assertEqual(validate_service(own), [])

    def test_service_folder_creation_triggers_module_hook_without_touching_module(self):
        self.assertEqual(self.run_hook("detect-changes.py", "UserPromptSubmit"), {})
        (self.module / "services").mkdir()
        feedback = self.run_hook("validate-module.py", "Stop")
        self.assertEqual(feedback.get("decision"), "block", feedback)
        self.assertIn("[module-no-services]", feedback["reason"])

    def test_nested_service_creation_triggers_both_hooks(self):
        self.assertEqual(self.run_hook("detect-changes.py", "UserPromptSubmit"), {})
        self.write("services/pyme-meeting-coordination.service.ts", service_text("PymeMeetingCoordination"))
        module_feedback = self.run_hook("validate-module.py", "Stop")
        service_feedback = self.run_hook("validate-service.py", "Stop")
        self.assertIn("[module-no-services]", module_feedback.get("reason", ""), module_feedback)
        self.assertIn("[service-placement]", service_feedback.get("reason", ""), service_feedback)

    def test_removing_services_folder_clears_module_feedback(self):
        self.assertEqual(self.run_hook("detect-changes.py", "UserPromptSubmit"), {})
        (self.module / "services").mkdir()
        self.assertIn("[module-no-services]", self.run_hook("validate-module.py", "Stop").get("reason", ""))
        (self.module / "services").rmdir()
        self.assertEqual(self.run_hook("validate-module.py", "Stop"), {})


if __name__ == "__main__":
    unittest.main()
