"""Pruebas de seguridad: hashing, JWT y bloqueo por intentos fallidos."""

from datetime import datetime, timezone

from app.core.security import create_access_token, decode_token, hash_password, verify_password
from app.domains.users.models import User
from app.domains.users.repository import UserRepository


def test_password_hashing_roundtrip():
    hashed = hash_password("Secret123!")
    assert hashed != "Secret123!"
    assert verify_password("Secret123!", hashed) is True
    assert verify_password("wrong", hashed) is False


def test_jwt_roundtrip():
    token = create_access_token("1", 7, "superadmin")
    payload = decode_token(token)
    assert payload["sub"] == "1"
    assert payload["tid"] == 7
    assert payload["role"] == "superadmin"
    assert payload["type"] == "access"


def test_failed_login_lockout(db, make_tenant):
    tenant_id = make_tenant()
    user = User(
        tenant_id=tenant_id,
        username="lockme",
        email="lockme@example.com",
        full_name="Lock Me",
        hashed_password=hash_password("x"),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    repo = UserRepository(db)
    for _ in range(5):
        repo.register_failed_login(user)
    db.refresh(user)

    assert user.locked_until is not None
    locked = user.locked_until
    if locked.tzinfo is not None:
        locked = locked.replace(tzinfo=None)
    assert locked > datetime.utcnow()
    assert user.failed_login_attempts >= 5


def test_reset_failed_login(db, make_tenant):
    tenant_id = make_tenant()
    user = User(
        tenant_id=tenant_id,
        username="resetme",
        email="reset@example.com",
        full_name="Reset Me",
        hashed_password=hash_password("x"),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    repo = UserRepository(db)
    repo.register_failed_login(user)
    repo.reset_failed_login(user)
    db.refresh(user)
    assert user.failed_login_attempts == 0
    assert user.locked_until is None
