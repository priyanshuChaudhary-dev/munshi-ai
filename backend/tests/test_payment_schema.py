import unittest
from decimal import Decimal

from pydantic import ValidationError

from app.schemas.payment import PaymentCreate


class PaymentSchemaTests(unittest.TestCase):
    def test_payment_details_are_trimmed_and_currency_is_mock_inr(self):
        request = PaymentCreate(
            provider="mock",
            payee="  City Power  ",
            reason="  Electricity bill  ",
            bill_reference="  ELEC-104  ",
            amount=Decimal("850.50"),
            currency="INR",
        )

        self.assertEqual(request.payee, "City Power")
        self.assertEqual(request.reason, "Electricity bill")
        self.assertEqual(request.bill_reference, "ELEC-104")

    def test_non_mock_or_non_inr_payment_is_rejected(self):
        valid_fields = {
            "payee": "City Power",
            "reason": "Electricity bill",
            "amount": Decimal("850.50"),
        }

        with self.assertRaises(ValidationError):
            PaymentCreate(provider="stripe", **valid_fields)

        with self.assertRaises(ValidationError):
            PaymentCreate(provider="mock", currency="USD", **valid_fields)

    def test_blank_payee_or_reason_is_rejected(self):
        with self.assertRaises(ValidationError):
            PaymentCreate(
                provider="mock",
                payee="  ",
                reason="Electricity bill",
                amount=Decimal("850.50"),
            )

        with self.assertRaises(ValidationError):
            PaymentCreate(
                provider="mock",
                payee="City Power",
                reason=" ",
                amount=Decimal("850.50"),
            )


if __name__ == "__main__":
    unittest.main()
