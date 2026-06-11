"""Password hashing, JWT minting/verification, and BYOK envelope encryption.

Design: docs/08-security-design.md §3–4.
"""

from __future__ import annotations

import base64
import hashlib
import os
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from storyforge.core.config import get_settings

# Argon2id with explicit, reviewed parameters (docs/08 §3)
_hasher = PasswordHasher(time_cost=3, memory_cost=64 * 1024, parallelism=2)

ACCESS_KIND = "access"
REFRESH_KIND = "refresh"


# ── Passwords ────────────────────────────────────────────────────────────────
def hash_password(plain: str) -> str:
    return _hasher.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _hasher.verify(hashed, plain)
    except VerifyMismatchError:
        return False


# ── JWT ──────────────────────────────────────────────────────────────────────
def _mint(sub: str, kind: str, ttl: timedelta, extra: dict[str, Any] | None = None) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": sub,
        "kind": kind,
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int((now + ttl).timestamp()),
        **(extra or {}),
    }
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def mint_access_token(user_id: str) -> str:
    ttl = timedelta(minutes=get_settings().access_token_ttl_minutes)
    return _mint(user_id, ACCESS_KIND, ttl)


def mint_refresh_token(user_id: str, family_id: str) -> str:
    ttl = timedelta(days=get_settings().refresh_token_ttl_days)
    return _mint(user_id, REFRESH_KIND, ttl, extra={"family": family_id})


def decode_token(token: str, expected_kind: str) -> dict[str, Any]:
    """Decode + verify; raises jwt.PyJWTError on any failure."""
    payload = jwt.decode(token, get_settings().secret_key, algorithms=["HS256"])
    if payload.get("kind") != expected_kind:
        raise jwt.InvalidTokenError(f"expected {expected_kind} token")
    return payload


def token_fingerprint(token: str) -> str:
    """Stable hash for storing refresh tokens server-side (raw token never stored)."""
    return hashlib.sha256(token.encode()).hexdigest()


# ── BYOK envelope encryption (docs/08 §4) ────────────────────────────────────
def _master_key() -> bytes:
    raw = get_settings().byok_master_key
    if not raw:
        raise RuntimeError("BYOK_MASTER_KEY is not configured; stored provider keys are disabled")
    return base64.b64decode(raw)


def encrypt_provider_key(api_key: str, *, aad: str) -> tuple[bytes, bytes]:
    """Returns (ciphertext, wrapped_data_key). One random data key per secret."""
    data_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ct = nonce + AESGCM(data_key).encrypt(nonce, api_key.encode(), aad.encode())
    wrap_nonce = os.urandom(12)
    wrapped = wrap_nonce + AESGCM(_master_key()).encrypt(wrap_nonce, data_key, b"storyforge-byok")
    return ct, wrapped


def decrypt_provider_key(ciphertext: bytes, wrapped_key: bytes, *, aad: str) -> str:
    data_key = AESGCM(_master_key()).decrypt(wrapped_key[:12], wrapped_key[12:], b"storyforge-byok")
    plain = AESGCM(data_key).decrypt(ciphertext[:12], ciphertext[12:], aad.encode())
    return plain.decode()
