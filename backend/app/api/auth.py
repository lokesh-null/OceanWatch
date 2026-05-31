"""
OceanWatch — Auth API Routes

Registration, login, password reset, refresh token, Google OAuth.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.auth import (
    AuthResponse,
    ForgotPasswordRequest,
    GoogleLoginRequest,
    LoginRequest,
    PasswordResetTokenResponse,
    RefreshTokenRequest,
    RegisterRequest,
    ResetPasswordRequest,
    SecurityAnswerRequest,
    SecurityQuestionResponse,
    TokenResponse,
    UserResponse,
)
from app.schemas.common import ResponseEnvelope
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=ResponseEnvelope, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Register a new user account."""
    service = AuthService(db)
    try:
        user = await service.register(
            username=payload.username,
            email=payload.email,
            password=payload.password,
            role=payload.role,
            phone_number=payload.phone_number,
            full_name=payload.full_name,
            security_question=payload.security_question,
            security_answer=payload.security_answer,
        )
        user_resp = UserResponse(
            id=user.id, username=user.username, email=user.email,
            phone_number=user.phone_number, role=user.role.value,
            full_name=user.full_name, profile_image=user.profile_image,
            verification_status=user.verification_status.value,
            authority_badge=user.authority_badge,
            reputation_score=user.reputation_score,
            total_reports=user.total_reports,
            created_at=user.created_at,
            last_login=user.last_login,
            preferences=user.preferences,
        )
        return ResponseEnvelope(success=True, message="Registration successful", data=user_resp.model_dump(mode="json"))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login", response_model=ResponseEnvelope)
async def login(payload: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    """Authenticate user and return tokens."""
    service = AuthService(db)
    try:
        user, access_token, refresh_token = await service.login(
            identifier=payload.identifier,
            password=payload.password,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        data = {
            "user": UserResponse(
                id=user.id, username=user.username, email=user.email,
                phone_number=user.phone_number, role=user.role.value,
                full_name=user.full_name, profile_image=user.profile_image,
                verification_status=user.verification_status.value,
                authority_badge=user.authority_badge,
                reputation_score=user.reputation_score,
                total_reports=user.total_reports,
                created_at=user.created_at,
                last_login=user.last_login,
                preferences=user.preferences,
            ).model_dump(mode="json"),
            "tokens": {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": 1800,
            },
        }
        return ResponseEnvelope(success=True, message="Login successful", data=data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.post("/google-login", response_model=ResponseEnvelope)
async def google_login(payload: GoogleLoginRequest, db: AsyncSession = Depends(get_db)):
    """Authenticate via Google OAuth."""
    # Placeholder — verify Google token with httpx
    return ResponseEnvelope(
        success=False,
        message="Google OAuth integration placeholder. Configure GOOGLE_CLIENT_ID.",
        data=None,
    )


@router.post("/forgot-password", response_model=ResponseEnvelope)
async def forgot_password(payload: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Start forgot password flow — returns security question."""
    service = AuthService(db)
    try:
        question = await service.get_security_question(payload.email)
        return ResponseEnvelope(
            success=True,
            message="Security question retrieved",
            data={"security_question": question},
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/verify-security-answer", response_model=ResponseEnvelope)
async def verify_security_answer(payload: SecurityAnswerRequest, db: AsyncSession = Depends(get_db)):
    """Verify security answer and issue reset token."""
    service = AuthService(db)
    try:
        token = await service.verify_security_answer(payload.email, payload.security_answer)
        return ResponseEnvelope(
            success=True,
            message="Security answer verified",
            data={"reset_token": token},
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/reset-password", response_model=ResponseEnvelope)
async def reset_password(payload: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Reset password with valid reset token."""
    service = AuthService(db)
    try:
        await service.reset_password(payload.token, payload.new_password)
        return ResponseEnvelope(success=True, message="Password reset successful")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/refresh-token", response_model=ResponseEnvelope)
async def refresh_token(payload: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """Exchange refresh token for new token pair."""
    service = AuthService(db)
    try:
        access, refresh = await service.refresh_access_token(payload.refresh_token)
        return ResponseEnvelope(
            success=True,
            message="Tokens refreshed",
            data={
                "access_token": access,
                "refresh_token": refresh,
                "token_type": "bearer",
                "expires_in": 1800,
            },
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.get("/me", response_model=ResponseEnvelope)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current authenticated user profile."""
    data = UserResponse(
        id=current_user.id, username=current_user.username, email=current_user.email,
        phone_number=current_user.phone_number, role=current_user.role.value,
        full_name=current_user.full_name, profile_image=current_user.profile_image,
        verification_status=current_user.verification_status.value,
        authority_badge=current_user.authority_badge,
        reputation_score=current_user.reputation_score,
        total_reports=current_user.total_reports,
        created_at=current_user.created_at,
        last_login=current_user.last_login,
        preferences=current_user.preferences,
    ).model_dump(mode="json")
    return ResponseEnvelope(success=True, data=data)
