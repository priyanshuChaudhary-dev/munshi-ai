
from app.database.session import SessionLocal
from app.models import User


def create_dev_user():
    db = SessionLocal()

    try:
        email = "dev@munshi.local"

        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            print("Development user already exists.")
            return

        user = User(
            name="Munshi Developer",
            email=email,
            is_active=True,
        )

        db.add(user)
        db.commit()

        print("Development user created successfully.")
        print("User ID:", user.id)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_dev_user()
