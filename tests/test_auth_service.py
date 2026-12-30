import sqlite3

import pytest

from services.auth_service import AuthenticationService


def test_account_creation_and_login_are_case_insensitive(tmp_path):
    service = AuthenticationService(tmp_path / "accounts.sqlite3")

    account = service.create_account("  User@Example.com ", "correct-horse-27")

    assert account.email == "user@example.com"
    assert service.authenticate("USER@example.com", "correct-horse-27") == account
    assert service.authenticate("user@example.com", "incorrect-password") is None


def test_duplicate_email_and_weak_password_are_rejected(tmp_path):
    service = AuthenticationService(tmp_path / "accounts.sqlite3")
    service.create_account("user@example.com", "correct-horse-27")

    with pytest.raises(ValueError, match="already exists"):
        service.create_account("USER@example.com", "another-password")
    with pytest.raises(ValueError, match="at least 8"):
        service.create_account("other@example.com", "short")
    with pytest.raises(ValueError, match="valid email"):
        service.create_account("not-an-email", "correct-horse-27")


def test_password_is_stored_as_a_salted_hash(tmp_path):
    database_path = tmp_path / "accounts.sqlite3"
    service = AuthenticationService(database_path)
    service.create_account("user@example.com", "correct-horse-27")

    with sqlite3.connect(database_path) as connection:
        salt, password_hash = connection.execute(
            "SELECT salt, password_hash FROM accounts"
        ).fetchone()

    assert salt != "correct-horse-27"
    assert password_hash != "correct-horse-27"
    assert salt != password_hash


def test_repeated_failed_logins_temporarily_lock_account(tmp_path):
    service = AuthenticationService(tmp_path / "accounts.sqlite3")
    service.create_account("user@example.com", "correct-horse-27")

    for _ in range(5):
        assert service.authenticate("user@example.com", "wrong-password") is None

    assert service.authenticate("user@example.com", "correct-horse-27") is None
