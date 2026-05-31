"""OceanWatch — Auth Schemas (SQLite-compatible)"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    phone_number: Optional[str] = Field(None, max_length=20)
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str
    role: str = Field(default="citizen")
    full_name: Optional[str] = Field(None, max_length=150)
    security_question: Optional[str] = Field(None, max_length=255)
    security_answer: Optional[str] = Field(None, max_length=255)

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v, info):
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v

    @field_validator("role")
    @classmethod
    def valid_role(cls, v):
        allowed = {"citizen", "authority", "response_team"}
        if v not in allowed:
            raise ValueError(f"Role must be one of: {allowed}")
        return v


class LoginRequest(BaseModel):
    identifier: str = Field(..., description="Email or phone number")
    password: str


class GoogleLoginRequest(BaseModel):
    token: str = Field(..., description="Google OAuth ID token")


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class SecurityAnswerRequest(BaseModel):
    email: EmailStr
    security_answer: str


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v, info):
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("Passwords do not match")
        return v


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):
    class Config:
        from_attributes = True

    id: str
    username: str
    email: str
    phone_number: Optional[str] = None
    role: str
    full_name: Optional[str] = None
    profile_image: Optional[str] = None
    verification_status: str = "pending"
    authority_badge: Optional[str] = None
    reputation_score: float = 0
    total_reports: int = 0
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    preferences: Optional[str] = None


class AuthResponse(BaseModel):
    user: UserResponse
    tokens: TokenResponse


class SecurityQuestionResponse(BaseModel):
    security_question: str


class PasswordResetTokenResponse(BaseModel):
    message: str
    reset_token: str
