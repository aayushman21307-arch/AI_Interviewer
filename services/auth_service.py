import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Optional


_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PASSWORD_ITERATIONS = 600_000
_DUMMY_SALT = b"ai-interviewer-auth"
_MAX_LOGIN_ATTEMPTS = 5
_LOCKOUT_SECONDS = 15 * 60


@dataclass(frozen=True)
class Account:
    email: str


class AuthenticationService:
    def __init__(self, database_path: Optional[Path] = None):
        self.database_path = database_path or (
            Path(__file__).resolve().parents[1] / "storage" / "accounts.sqlite3"
        )
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def create_account(self, email: str, password: str) -> Account:
        normalized_email = self._normalize_email(email)
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters.")
        if len(password) > 128:
            raise ValueError("Password must be 128 characters or fewer.")

        salt = secrets.token_bytes(16)
        password_hash = self._derive_password(password, salt, _PASSWORD_ITERATIONS)
        try:
            with self._connection() as connection:
                connection.execute(
                    """
                    INSERT INTO accounts (email, salt, password_hash, iterations)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        normalized_email,
                        salt.hex(),
                        password_hash.hex(),
                        _PASSWORD_ITERATIONS,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError("An account with this email already exists.") from exc

        return Account(email=normalized_email)

    def authenticate(self, email: str, password: str) -> Optional[Account]:
        try:
            normalized_email = self._normalize_email(email)
        except ValueError:
            self._derive_password(password[:128], _DUMMY_SALT, _PASSWORD_ITERATIONS)
            return None

        with self._connection() as connection:
            row = connection.execute(
                """
                SELECT email, salt, password_hash, iterations,
                       failed_attempts, locked_until
                FROM accounts
                WHERE email = ?
                """,
                (normalized_email,),
            ).fetchone()

            if row is None:
                self._derive_password(password[:128], _DUMMY_SALT, _PASSWORD_ITERATIONS)
                return None

            if len(password) > 128:
                candidate_hash = b""
            else:
                candidate_hash = self._derive_password(
                    password,
                    bytes.fromhex(row["salt"]),
                    row["iterations"],
                )

            now = time.time()
            if row["locked_until"] is not None and row["locked_until"] > now:
                return None

            password_matches = hmac.compare_digest(
                candidate_hash,
                bytes.fromhex(row["password_hash"]),
            )
            if password_matches:
                connection.execute(
                    """
                    UPDATE accounts
                    SET failed_attempts = 0, locked_until = NULL
                    WHERE email = ?
                    """,
                    (normalized_email,),
                )
                return Account(email=row["email"])

            failed_attempts = row["failed_attempts"] + 1
            locked_until = (
                now + _LOCKOUT_SECONDS
                if failed_attempts >= _MAX_LOGIN_ATTEMPTS
                else None
            )
            connection.execute(
                """
                UPDATE accounts
                SET failed_attempts = ?, locked_until = ?
                WHERE email = ?
                """,
                (failed_attempts, locked_until, normalized_email),
            )
            return None

    @staticmethod
    def _normalize_email(email: str) -> str:
        normalized = email.strip().casefold()
        if len(normalized) > 320 or not _EMAIL_PATTERN.fullmatch(normalized):
            raise ValueError("Enter a valid email address.")
        return normalized

    @staticmethod
    def _derive_password(password: str, salt: bytes, iterations: int) -> bytes:
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations,
            dklen=32,
        )

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize_database(self) -> None:
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS accounts (
                    id INTEGER PRIMARY KEY,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    salt TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    iterations INTEGER NOT NULL,
                    failed_attempts INTEGER NOT NULL DEFAULT 0,
                    locked_until REAL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
