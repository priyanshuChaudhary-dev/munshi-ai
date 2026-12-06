from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models import User


def get_current_user(db: Session = Depends(get_db)):
    """
    Temporary development authentication.
    Replace with Google OAuth before production.
    """

    # Find an existing development user.
    user = db.query(User).filter(
        User.email == "dev@munshi.local"
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Development user not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="User account is inactive",
        )

    return user
