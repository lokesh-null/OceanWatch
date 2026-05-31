"""
OceanWatch — Auth Service (SQLite-compatible)
"""

import logging
from datetime import datetime, timezone
from typing import Optional, Tuple

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.models.user import LoginSession, TokenBlacklist, User
from app.utils.security import (
    create_access_token, create_password_reset_token, create_refresh_token,
    decode_token, hash_password, verify_password, verify_password_reset_token,
)

settings = get_settings()
logger = logging.getLogger("oceanwatch.auth")


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(
        self, username: str, email: str, password: str, role: str,
        phone_number: Optional[str] = None, full_name: Optional[str] = None,
        security_question: Optional[str] = None, security_answer: Optional[str] = None,
    ) -> User:
        existing = await self.db.execute(
            select(User).where(or_(User.email == email, User.username == username))
        )
        if existing.scalar_one_or_none():
            raise ValueError("Email or username already registered")

        verification = "verified"
        if role == "authority":
            domain = email.split("@")[-1]
            if domain in settings.authority_domains:
                verification = "verified"
            else:
                verification = "pending"

        user = User(
            username=username, email=email, phone_number=phone_number,
            password_hash=hash_password(password), role=role,
            full_name=full_name, verification_status=verification,
            security_question=security_question,
            security_answer_hash=hash_password(security_answer) if security_answer else None,
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        logger.info(f"User registered: {username} role={role}")
        return user

    async def login(
        self, identifier: str, password: str,
        ip_address: Optional[str] = None, user_agent: Optional[str] = None,
    ) -> Tuple[User, str, str]:
        result = await self.db.execute(
            select(User).where(or_(User.email == identifier, User.phone_number == identifier))
        )
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.password_hash):
            raise ValueError("Invalid credentials")
        if not user.is_active:
            raise ValueError("Account is suspended")
        if user.role == "authority" and user.verification_status == "pending":
            raise ValueError("Authority account pending verification")

        access_token = create_access_token(str(user.id), user.role)
        refresh_token, refresh_jti = create_refresh_token(str(user.id))

        user.last_login = datetime.now(timezone.utc)
        user.last_login_ip = ip_address
        user.login_count += 1

        session = LoginSession(
            user_id=str(user.id), ip_address=ip_address,
            user_agent=user_agent, refresh_token_jti=refresh_jti,
        )
        self.db.add(session)
        await self.db.flush()
        logger.info(f"User logged in: {user.username}")
        return user, access_token, refresh_token

    async def refresh_access_token(self, refresh_token: str) -> Tuple[str, str]:
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise ValueError("Invalid refresh token")

        jti = payload.get("jti")
        blacklisted = await self.db.execute(
            select(TokenBlacklist).where(TokenBlacklist.jti == jti)
        )
        if blacklisted.scalar_one_or_none():
            raise ValueError("Refresh token has been revoked")

        user_id = payload.get("sub")
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user or not user.is_active:
            raise ValueError("User not found or suspended")

        old_blacklist = TokenBlacklist(
            jti=jti, token_type="refresh", user_id=str(user.id),
            expires_at=datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
        )
        self.db.add(old_blacklist)

        new_access = create_access_token(str(user.id), user.role)
        new_refresh, new_jti = create_refresh_token(str(user.id))
        await self.db.flush()
        return new_access, new_refresh

    async def get_security_question(self, email: str) -> str:
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("User not found")
        if not user.security_question:
            raise ValueError("No security question set")
        return user.security_question

    async def verify_security_answer(self, email: str, answer: str) -> str:
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("User not found")
        if not user.security_answer_hash:
            raise ValueError("No security answer set")
        if not verify_password(answer, user.security_answer_hash):
            raise ValueError("Incorrect security answer")
        return create_password_reset_token(email)

    async def reset_password(self, token: str, new_password: str):
        email = verify_password_reset_token(token)
        if not email:
            raise ValueError("Invalid or expired reset token")
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("User not found")
        user.password_hash = hash_password(new_password)
        await self.db.flush()
        logger.info(f"Password reset for: {email}")

    async def logout(self, token: str, user_id: str):
        payload = decode_token(token)
        if payload and payload.get("jti"):
            blacklist = TokenBlacklist(
                jti=payload["jti"], token_type="access", user_id=str(user_id),
                expires_at=datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
            )
            self.db.add(blacklist)
            await self.db.flush()
