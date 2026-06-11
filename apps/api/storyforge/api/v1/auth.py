"""Auth: register, login, refresh (rotation + reuse detection), me.

Flow design: docs/06 §2 · threat model: docs/08 §3–4.
OAuth (GitHub/Google) lands in S1 follow-up (docs/20 §9 next-PRs).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import jwt as pyjwt
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from storyforge.api.deps import get_current_user
from storyforge.core.config import get_settings
from storyforge.core.security import (
    REFRESH_KIND,
    decode_token,
    hash_password,
    mint_access_token,
    mint_refresh_token,
    token_fingerprint,
    verify_password,
)
from storyforge.db.base import get_session
from storyforge.db.models import RefreshToken, User
from storyforge.schemas import LoginIn, RefreshIn, RegisterIn, TokenPair, UserOut

router = APIRouter()


async def _issue_pair(
    session: AsyncSession, user: User, family_id: uuid.UUID | None = None
) -> TokenPair:
    settings = get_settings()
    family = family_id or uuid.uuid4()
    refresh = mint_refresh_token(str(user.id), str(family))
    session.add(
        RefreshToken(
            user_id=user.id,
            family_id=family,
            token_hash=token_fingerprint(refresh),
            expires_at=datetime.now(UTC).replace(tzinfo=None)
            + timedelta(days=settings.refresh_token_ttl_days),
        )
    )
    return TokenPair(
        access_token=mint_access_token(str(user.id)),
        refresh_token=refresh,
        expires_in=settings.access_token_ttl_minutes * 60,
    )


@router.post("/register", response_model=TokenPair, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterIn, session: AsyncSession = Depends(get_session)) -> TokenPair:
    email = payload.email.lower()
    exists = await session.scalar(select(User.id).where(User.email == email))
    if exists:
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name,
    )
    session.add(user)
    await session.flush()
    return await _issue_pair(session, user)


@router.post("/login", response_model=TokenPair)
async def login(payload: LoginIn, session: AsyncSession = Depends(get_session)) -> TokenPair:
    user = await session.scalar(select(User).where(User.email == payload.email.lower()))
    # Constant-shape failure: same error for unknown email and wrong password.
    if (
        user is None
        or not user.password_hash
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account disabled")
    return await _issue_pair(session, user)


@router.post("/refresh", response_model=TokenPair)
async def refresh(payload: RefreshIn, session: AsyncSession = Depends(get_session)) -> TokenPair:
    try:
        claims = decode_token(payload.refresh_token, REFRESH_KIND)
    except pyjwt.PyJWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token") from exc

    user_id = uuid.UUID(claims["sub"])
    family_id = uuid.UUID(claims["family"])
    fingerprint = token_fingerprint(payload.refresh_token)

    row = await session.scalar(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.family_id == family_id,
            RefreshToken.token_hash == fingerprint,
        )
    )
    if row is None or row.revoked_at is not None:
        # Reuse of a rotated/unknown token → revoke the entire family (docs/08 §3).
        await session.execute(
            update(RefreshToken)
            .where(RefreshToken.family_id == family_id)
            .values(revoked_at=datetime.now(UTC).replace(tzinfo=None))
        )
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Refresh token reuse detected")

    row.revoked_at = datetime.now(UTC).replace(tzinfo=None)  # rotate: old token dies
    user = await session.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Unknown user")
    return await _issue_pair(session, user, family_id=family_id)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(payload: RefreshIn, session: AsyncSession = Depends(get_session)) -> None:
    try:
        claims = decode_token(payload.refresh_token, REFRESH_KIND)
    except pyjwt.PyJWTError:
        return  # already invalid — nothing to revoke
    await session.execute(
        update(RefreshToken)
        .where(RefreshToken.family_id == uuid.UUID(claims["family"]))
        .values(revoked_at=datetime.now(UTC).replace(tzinfo=None))
    )


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)) -> User:
    return user
