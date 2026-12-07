import json
import unittest
from unittest.mock import patch
from urllib.error import URLError
from urllib.request import ProxyHandler

from fastapi import HTTPException

from app.core.config import settings
from app.schemas.assistant import AssistantTaskRequest
from app.services.assistant_service import _call_ollama, plan_assistant_task


class FakeResponse:
    def __init__(self, message):
        self.message = message

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return None

    def read(self):
        return json.dumps({"message": self.message}).encode("utf-8")


class FakeOpener:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.request = None

    def open(self, request, timeout):
        self.request = request
        if self.error:
            raise self.error
        return self.response


class AssistantServiceTests(unittest.TestCase):
    def test_ready_plan_uses_only_the_payment_draft_tool(self):
        tool_arguments = {
            "payee": "City Power",
            "reason": "Electricity bill",
            "amount": "850.50",
            "currency": "INR",
            "bill_reference": "UTILITY-TEST-014",
        }
        opener = FakeOpener(FakeResponse({
            "tool_calls": [{
                "function": {
                    "name": "prepare_payment_draft",
                    "arguments": tool_arguments,
                }
            }]
        }))
        with patch(
            "app.services.assistant_service.build_opener",
            return_value=opener,
        ) as build_opener:
            plan = plan_assistant_task(
                AssistantTaskRequest(
                    task=(
                        "Prepare an INR 850.50 payment to City Power "
                        "for the electricity bill."
                    )
                )
            )

        payload = json.loads(opener.request.data)
        tool_names = {
            tool["function"]["name"] for tool in payload["tools"]
        }
        self.assertEqual(plan.status, "ready")
        self.assertEqual(plan.payment.payee, "City Power")
        self.assertEqual(plan.payment.reason, "Electricity bill")
        self.assertEqual(str(plan.payment.amount), "850.50")
        self.assertEqual(plan.payment.bill_reference, "UTILITY-TEST-014")
        self.assertFalse(payload["think"])
        self.assertEqual(
            tool_names,
            {"prepare_payment_draft", "respond_without_action"},
        )
        self.assertFalse(
            any("approve" in name or "execute" in name for name in tool_names)
        )
        self.assertEqual(payload["model"], settings.OLLAMA_MODEL)
        self.assertIsInstance(build_opener.call_args.args[0], ProxyHandler)
        self.assertEqual(build_opener.call_args.args[0].proxies, {})

    def test_missing_payment_details_return_clarification_without_action(self):
        model_response = {
            "tool_calls": [{
                "function": {
                    "name": "respond_without_action",
                    "arguments": {
                        "status": "needs_clarification",
                        "summary": "Payment details are missing.",
                        "clarification": "What is the exact amount and payee?",
                    },
                }
            }]
        }
        with patch(
            "app.services.assistant_service.build_opener",
            return_value=FakeOpener(FakeResponse(model_response)),
        ):
            plan = _call_ollama("Please pay my electricity bill.")

        self.assertEqual(plan.status, "needs_clarification")
        self.assertIsNone(plan.payment)
        self.assertIn("bill reference is optional", plan.clarification)

    def test_non_payment_task_is_unsupported(self):
        model_response = {
            "tool_calls": [{
                "function": {
                    "name": "respond_without_action",
                    "arguments": {
                        "status": "unsupported",
                        "summary": "Refund chasing is not supported.",
                        "clarification": None,
                    },
                }
            }]
        }
        with patch(
            "app.services.assistant_service.build_opener",
            return_value=FakeOpener(FakeResponse(model_response)),
        ):
            plan = _call_ollama("Chase my refund.")

        self.assertEqual(plan.status, "unsupported")
        self.assertIsNone(plan.payment)
        self.assertIsNone(plan.clarification)
        self.assertIn("not supported", plan.summary)

    def test_multiple_tool_calls_are_rejected(self):
        model_response = {
            "tool_calls": [
                {"function": {"name": "respond_without_action", "arguments": {}}},
                {"function": {"name": "prepare_payment_draft", "arguments": {}}},
            ]
        }
        with patch(
            "app.services.assistant_service.build_opener",
            return_value=FakeOpener(FakeResponse(model_response)),
        ):
            with self.assertRaises(HTTPException) as error:
                _call_ollama("Pay a bill.")

        self.assertEqual(error.exception.status_code, 502)

    def test_freeform_model_text_is_not_accepted_without_a_tool_call(self):
        model_response = {"content": "I have prepared the payment."}
        with patch(
            "app.services.assistant_service.build_opener",
            return_value=FakeOpener(FakeResponse(model_response)),
        ):
            with self.assertRaises(HTTPException) as error:
                _call_ollama("Pay a bill.")

        self.assertEqual(error.exception.status_code, 502)

    def test_invalid_payment_tool_arguments_are_rejected(self):
        model_response = {
            "tool_calls": [{
                "function": {
                    "name": "prepare_payment_draft",
                    "arguments": {
                        "payee": "City Power",
                        "reason": "Electricity bill",
                        "amount": "850.50",
                        "currency": "USD",
                        "bill_reference": None,
                    },
                }
            }]
        }
        with patch(
            "app.services.assistant_service.build_opener",
            return_value=FakeOpener(FakeResponse(model_response)),
        ):
            with self.assertRaises(HTTPException) as error:
                _call_ollama("Pay USD 850.50.")

        self.assertEqual(error.exception.status_code, 502)

    def test_ollama_http_error_is_reported_as_unavailable(self):
        with patch(
            "app.services.assistant_service.build_opener",
            return_value=FakeOpener(error=URLError("connection refused")),
        ):
            with self.assertRaises(HTTPException) as error:
                _call_ollama("Prepare an INR payment")

        self.assertEqual(error.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
