import unittest
from types import SimpleNamespace
from uuid import uuid4

from fastapi import HTTPException

from app.core.dependencies import get_current_user


class AuthDependencyTests(unittest.TestCase):
    def test_requires_session_user_id(self):
        request = SimpleNamespace(session={})

        with self.assertRaises(HTTPException) as error:
            get_current_user(request, db=None)

        self.assertEqual(error.exception.status_code, 401)

    def test_rejects_malformed_session_user_id(self):
        request = SimpleNamespace(session={"user_id": "not-a-uuid"})

        with self.assertRaises(HTTPException) as error:
            get_current_user(request, db=None)

        self.assertEqual(error.exception.status_code, 401)

    def test_returns_active_session_user(self):
        user_id = uuid4()
        user = SimpleNamespace(id=user_id, is_active=True)
        request = SimpleNamespace(session={"user_id": str(user_id)})
        database = SimpleNamespace(get=lambda model, key: user)

        self.assertIs(get_current_user(request, database), user)

    def test_rejects_inactive_session_user(self):
        user_id = uuid4()
        user = SimpleNamespace(id=user_id, is_active=False)
        request = SimpleNamespace(session={"user_id": str(user_id)})
        database = SimpleNamespace(get=lambda model, key: user)

        with self.assertRaises(HTTPException) as error:
            get_current_user(request, database)

        self.assertEqual(error.exception.status_code, 403)


if __name__ == "__main__":
    unittest.main()
