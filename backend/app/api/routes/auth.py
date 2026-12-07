from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import RedirectResponse
from authlib.integrations.starlette_client import OAuth, OAuthError
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _google_client():
    oauth = OAuth()
    oauth.register(
        name="google",
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        server_metadata_url=(
            "https://accounts.google.com/.well-known/openid-configuration"
        ),
        client_kwargs={"scope": "openid email profile"},
    )
    return oauth.create_client("google")


def _auth_error_redirect(error: str) -> RedirectResponse:
    return RedirectResponse(
        f"{settings.frontend_origin}/?auth_error={error}",
        status_code=303,
    )


@router.get("/login")
async def google_login(request: Request):
    if not settings.google_oauth_configured:
        return _auth_error_redirect("not_configured")

    client = _google_client()
    return await client.authorize_redirect(
        request,
        settings.GOOGLE_REDIRECT_URI,
    )


@router.get("/callback")
async def google_callback(
    request: Request,
    db: Session = Depends(get_db),
):
    if not settings.google_oauth_configured:
        return _auth_error_redirect("not_configured")

    try:
        token = await _google_client().authorize_access_token(request)
    except OAuthError:
        return _auth_error_redirect("google_sign_in_failed")

    profile = token.get("userinfo")
    if not profile:
        return _auth_error_redirect("google_sign_in_failed")

    subject = profile.get("sub")
    email = profile.get("email")
    if (
        not isinstance(subject, str)
        or not subject
        or not isinstance(email, str)
        or not email
        or profile.get("email_verified") is not True
    ):
        return _auth_error_redirect("verified_email_required")

    email = email.strip().casefold()
    user = db.scalar(select(User).where(User.google_sub == subject))

    if user is None:
        user = db.scalar(
            select(User).where(func.lower(User.email) == email)
        )

        if user is not None and user.google_sub not in (None, subject):
            return _auth_error_redirect("account_conflict")

        if user is None:
            name = profile.get("name")
            user = User(
                name=(
                    name.strip()
                    if isinstance(name, str) and name.strip()
                    else email
                )[:100],
                email=email,
                google_sub=subject,
                is_active=True,
            )
            db.add(user)
        else:
            user.google_sub = subject

    if not user.is_active:
        return _auth_error_redirect("account_inactive")

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        user = db.scalar(select(User).where(User.google_sub == subject))
        if user is None or not user.is_active:
            return _auth_error_redirect("account_conflict")

    request.session.clear()
    request.session["user_id"] = str(user.id)
    return RedirectResponse(settings.frontend_origin, status_code=303)


@router.get("/me")
def read_current_user(
    current_user: User = Depends(get_current_user),
):
    return {
        "id": str(current_user.id),
        "name": current_user.name,
        "email": current_user.email,
    }


@router.post("/logout", status_code=204)
def logout(request: Request):
    request.session.clear()
    return Response(status_code=204)
