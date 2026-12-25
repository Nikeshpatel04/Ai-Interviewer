import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import auth


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "users.db"
        self.database_path = patch.object(auth, "AUTH_DB_PATH", self.database)
        self.database_path.start()
        self.addCleanup(self.database_path.stop)
        self.addCleanup(self.temp_dir.cleanup)

    def test_account_creation_normalizes_email_and_login_checks_password(self):
        account = auth.create_account("Ada Lovelace", " ADA@example.com ", "correct horse")

        self.assertEqual(account["email"], "ada@example.com")
        self.assertEqual(
            auth.verify_credentials("ADA@example.com", "correct horse"),
            account,
        )
        self.assertIsNone(auth.verify_credentials("ada@example.com", "wrong password"))
        self.assertIsNone(auth.verify_credentials("unknown@example.com", "correct horse"))

    def test_duplicate_email_is_rejected_case_insensitively(self):
        auth.create_account("Ada", "ada@example.com", "correct horse")

        with self.assertRaisesRegex(auth.AuthError, "already exists"):
            auth.create_account("Another Ada", "ADA@example.com", "another password")

    def test_invalid_email_and_short_password_are_rejected(self):
        with self.assertRaisesRegex(auth.AuthError, "valid email"):
            auth.create_account("Ada", "not-an-email", "correct horse")
        with self.assertRaisesRegex(auth.AuthError, "at least 8"):
            auth.create_account("Ada", "ada@example.com", "short")

    def test_password_is_not_stored_as_plaintext(self):
        auth.create_account("Ada", "ada@example.com", "correct horse")

        with closing(sqlite3.connect(self.database)) as connection:
            stored_salt, stored_hash = connection.execute(
                "SELECT password_salt, password_hash FROM users"
            ).fetchone()

        self.assertNotEqual(stored_hash, "correct horse")
        self.assertNotEqual(stored_salt, "correct horse")
        self.assertEqual(len(stored_salt), 32)
        self.assertEqual(len(stored_hash), 64)


if __name__ == "__main__":
    unittest.main()
