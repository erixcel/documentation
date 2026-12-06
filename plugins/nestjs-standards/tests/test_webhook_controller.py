"""Regresiones de la excepción de acuse HTTP en Controllers webhook."""
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1] / "hooks"
sys.path.insert(0, str(HOOKS))
from validators.controller import validate_controller  # noqa: E402


def controller(method_body, *, resource="monnet-webhook", service="webhookService"):
    return f"""import {{ Controller, Post, Res, HttpCode }} from '@nestjs/common';
@Controller('payments')
export class {''.join(p.capitalize() for p in resource.split('-'))}Controller {{
  constructor(private readonly {service}: WebhookService) {{}}
  @Post('payout')
  @HttpCode(200)
  @ApiOperation({{ summary: 'Webhook payout' }})
  @ApiResponse({{ status: 200, type: PayoutResultDto }})
  @ApiResponse({{ status: 401, type: HttpErrorDto }})
  @TraceNode({{ name: 'payout', type: 'controller', capture: {{ input: false, output: false }} }})
  payout(@Req() request: Request, @Res() res: Response) {{
    {method_body}
  }}
}}
"""


class ControllerWebhookRulesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "src/modules/payments"
        (self.folder / "dto").mkdir(parents=True)
        (self.folder / "dto/payout.dto.ts").write_text("export class PayoutDto {}")

    def check(self, code, *, filename="monnet-webhook.controller.ts"):
        file = self.folder / filename
        file.write_text(code, encoding="utf-8")
        return validate_controller(file)

    def test_webhook_allows_send_status_200_before_service_return(self):
        code = controller(
            "res.sendStatus(200);\\nreturn this.webhookService.payout(request.rawBody);"
        ).replace("\\n", "\n")
        self.assertEqual(self.check(code), [])

    def test_webhook_allows_other_valid_http_codes(self):
        for ack in (
            "res.sendStatus(202);",
            "res.sendStatus(204);",
            "res.sendStatus(401);",
            "res.status(200).send();",
            "res.status(202).end();",
        ):
            with self.subTest(ack=ack):
                self.assertEqual(
                    self.check(controller(f"{ack}\\nreturn this.webhookService.payout();".replace("\\n", "\n"))),
                    [],
                )

    def test_other_controllers_remain_single_return(self):
        good = controller("return this.userService.payout();", resource="user", service="userService")
        self.assertEqual(self.check(good, filename="user.controller.ts"), [])
        bad = controller(
            "res.sendStatus(200);\\nreturn this.userService.payout();".replace("\\n", "\n"),
            resource="user", service="userService",
        )
        self.assertTrue(any("Solo los webhooks" in e for e in self.check(bad, filename="user.controller.ts")))

    def test_webhooks_reject_other_statements_and_invalid_statuses(self):
        cases = (
            "res.sendStatus(99); return this.webhookService.payout();",
            "res.sendStatus(600); return this.webhookService.payout();",
            "res.sendStatus(200); res.sendStatus(200); return this.webhookService.payout();",
            "res.status(200).json({ ok: true }); return this.webhookService.payout();",
            "res.sendStatus(200); this.webhookService.payout();",
            "console.log('hello'); return this.webhookService.payout();",
        )
        for body in cases:
            with self.subTest(body=body):
                errors = self.check(controller(body))
                self.assertTrue(any("Solo los webhooks" in e for e in errors), str(errors))

    def test_webhook_does_not_gain_business_logic(self):
        bad = controller(
            "const ok = true; res.sendStatus(200); return this.webhookService.payout(ok);"
        )
        errors = self.check(bad)
        self.assertTrue(any("lógica de negocio" in e for e in errors))
        self.assertTrue(any("Solo los webhooks" in e for e in errors))

    def test_webhook_recognition_via_delegated_service(self):
        code = controller(
            "res.sendStatus(200); return this.webhookService.payout();",
            resource="monnet", service="webhookService",
        )
        self.assertEqual(self.check(code, filename="monnet.controller.ts"), [])


if __name__ == "__main__":
    unittest.main()
