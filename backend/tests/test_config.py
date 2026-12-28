"""La API no arranca sin una clave secreta propia."""

import pytest
from pydantic import ValidationError

from config import Settings


def test_secret_key_is_required(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None, database_url="x", test_database_url="x")


def test_short_secret_key_is_rejected():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, database_url="x", test_database_url="x", secret_key="corta")
