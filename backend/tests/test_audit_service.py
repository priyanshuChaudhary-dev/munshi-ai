import hashlib
import json
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi import HTTPException
from unittest.mock import patch

from app.models import Approval, AuditEvent, Payment
from app.services.approval_service import (
    create_payment_with_approval,
    decide_payment_approval,
)
from app.services.payment_service import execute_payment, validate_payment_approval


class FakeSession:
    def __init__(self, approval=None, payment=None):
        self.added = []
        self.approval = approval
        self.payment = payment
        self.commits = 0
        self.rollbacks = 0

    def add(self, instance):
        self.added.append(instance)

    def flush(self):
        for instance in self.added:
            if getattr(instance, "id", None) is None:
                instance.id = uuid4()

    def scalar(self, statement):
        model = statement.column_descriptions[0]["entity"]
        return {Approval: self.approval, Payment: self.payment}[model]

    def commit(self):
        self.commits += 1

    def refresh(self, instance):
        return None

    def rollback(self):
        self.rollbacks += 1


class AuditServiceTests(unittest.TestCase):
    def test_payment_request_is_logged_with_its_transaction(self):
        user_id = uuid4()
        db = FakeSession()

        payment = create_payment_with_approval(
            db=db,
            user_id=user_id,
            provider="mock",
            payee="Test Utilities",
            reason="Electricity bill",
            bill_reference="TEST-001",
            amount=Decimal("25.00"),
        )

        events = [item for item in db.added if isinstance(item, AuditEvent)]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_type, "payment.requested")
        self.assertEqual(events[0].user_id, user_id)
        self.assertEqual(events[0].payment_id, payment.id)
        approval = next(
            item for item in db.added if isinstance(item, Approval)
        )
        self.assertEqual(
            approval.action_payload["payee"],
            "Test Utilities",
        )
        self.assertEqual(
            approval.action_payload["reason"],
            "Electricity bill",
        )
        self.assertEqual(db.commits, 1)

    def test_approval_decision_is_logged(self):
        user_id = uuid4()
        approval_id = uuid4()
        payment_id = uuid4()
        payload = {
            "provider": "mock",
            "payee": "Test Utilities",
            "reason": "Electricity bill",
            "bill_reference": "TEST-002",
            "amount": "25.00",
            "currency": "INR",
        }
        payload_hash = hashlib.sha256(
            json.dumps(
                payload,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
        approval = Approval(
            id=approval_id,
            user_id=user_id,
            action_type="payment",
            action_payload=payload,
            payload_hash=payload_hash,
            amount=Decimal("25.00"),
            currency="INR",
            status="pending",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        )
        payment = Payment(
            id=payment_id,
            user_id=user_id,
            approval_id=approval_id,
            provider="mock",
            bill_reference="TEST-002",
            amount=Decimal("25.00"),
            currency="INR",
            status="pending_approval",
            idempotency_key="test-key",
        )
        db = FakeSession(approval=approval, payment=payment)

        result = decide_payment_approval(
            db=db,
            user_id=user_id,
            approval_id=approval_id,
            decision="approved",
        )

        events = [item for item in db.added if isinstance(item, AuditEvent)]
        self.assertEqual(result["approval_status"], "approved")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_type, "approval.approved")
        self.assertEqual(events[0].payment_id, payment_id)
        self.assertEqual(db.commits, 1)

    def test_legacy_payment_without_payee_cannot_be_approved(self):
        user_id = uuid4()
        approval_id = uuid4()
        payment_id = uuid4()
        payload = {
            "provider": "mock",
            "bill_reference": "LEGACY-001",
            "amount": "25.00",
            "currency": "INR",
        }
        payload_hash = hashlib.sha256(
            json.dumps(
                payload,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
        approval = Approval(
            id=approval_id,
            user_id=user_id,
            action_type="payment",
            action_payload=payload,
            payload_hash=payload_hash,
            amount=Decimal("25.00"),
            currency="INR",
            status="pending",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        )
        payment = Payment(
            id=payment_id,
            user_id=user_id,
            approval_id=approval_id,
            provider="mock",
            bill_reference="LEGACY-001",
            amount=Decimal("25.00"),
            currency="INR",
            status="pending_approval",
            idempotency_key="legacy-key",
        )
        db = FakeSession(approval=approval, payment=payment)

        with self.assertRaises(HTTPException) as error:
            decide_payment_approval(
                db=db,
                user_id=user_id,
                approval_id=approval_id,
                decision="approved",
            )

        self.assertEqual(error.exception.status_code, 400)
        self.assertEqual(approval.status, "pending")
        self.assertEqual(db.rollbacks, 1)

    def test_legacy_approved_payment_without_payee_cannot_execute(self):
        user_id = uuid4()
        approval_id = uuid4()
        payment_id = uuid4()
        payload = {
            "provider": "mock",
            "bill_reference": "LEGACY-002",
            "amount": "25.00",
            "currency": "INR",
        }
        payload_hash = hashlib.sha256(
            json.dumps(
                payload,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
        approval = Approval(
            id=approval_id,
            user_id=user_id,
            action_type="payment",
            action_payload=payload,
            payload_hash=payload_hash,
            amount=Decimal("25.00"),
            currency="INR",
            status="approved",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        )
        payment = Payment(
            id=payment_id,
            user_id=user_id,
            approval_id=approval_id,
            provider="mock",
            bill_reference="LEGACY-002",
            amount=Decimal("25.00"),
            currency="INR",
            status="pending_approval",
            idempotency_key="legacy-execute-key",
        )
        db = FakeSession(approval=approval, payment=payment)

        with self.assertRaises(HTTPException) as error:
            validate_payment_approval(db, user_id, payment_id)

        self.assertEqual(error.exception.status_code, 400)

    def test_expired_decision_is_logged_before_conflict_is_returned(self):
        user_id = uuid4()
        approval_id = uuid4()
        payment_id = uuid4()
        approval = Approval(
            id=approval_id,
            user_id=user_id,
            action_type="payment",
            action_payload={},
            payload_hash="",
            amount=Decimal("25.00"),
            currency="INR",
            status="pending",
            expires_at=datetime.now(timezone.utc) - timedelta(minutes=1),
        )
        payment = Payment(
            id=payment_id,
            user_id=user_id,
            approval_id=approval_id,
            provider="mock",
            bill_reference="TEST-003",
            amount=Decimal("25.00"),
            currency="INR",
            status="pending_approval",
            idempotency_key="expired-key",
        )
        db = FakeSession(approval=approval, payment=payment)

        with self.assertRaises(HTTPException) as error:
            decide_payment_approval(
                db=db,
                user_id=user_id,
                approval_id=approval_id,
                decision="approved",
            )

        events = [item for item in db.added if isinstance(item, AuditEvent)]
        self.assertEqual(error.exception.status_code, 409)
        self.assertEqual(approval.status, "expired")
        self.assertEqual(payment.status, "cancelled")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_type, "approval.expired")
        self.assertEqual(db.commits, 1)

    def test_payment_execution_outcome_is_logged(self):
        user_id = uuid4()
        payment = Payment(
            id=uuid4(),
            user_id=user_id,
            approval_id=uuid4(),
            provider="mock",
            bill_reference="TEST-004",
            amount=Decimal("25.00"),
            currency="INR",
            status="pending_approval",
            idempotency_key="execution-key",
        )
        db = FakeSession()
        provider_result = {
            "success": True,
            "provider_reference": "MOCK-TEST",
            "message": "Simulated payment successful",
        }

        with (
            patch(
                "app.services.payment_service.validate_payment_approval",
                return_value=(payment, None),
            ),
            patch(
                "app.services.payment_service.MockPaymentProvider"
            ) as provider_class,
        ):
            provider_class.return_value.charge.return_value = provider_result
            result = execute_payment(db, user_id, payment.id)

        events = [item for item in db.added if isinstance(item, AuditEvent)]
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(payment.provider_reference, "MOCK-TEST")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_type, "payment.succeeded")
        self.assertEqual(events[0].payment_id, payment.id)
        self.assertEqual(db.commits, 1)


if __name__ == "__main__":
    unittest.main()
