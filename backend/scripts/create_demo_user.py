from getpass import getpass

from sqlalchemy import select

from app.core.database import AppSessionLocal
from app.models.user import User
from app.auth.security import hash_password


def create_demo_user():

    email = "analyst@example.com"

    with AppSessionLocal() as db:

        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("Demo user already exists")
            return

        password = getpass("Enter demo user password: ")
        confirm_password = getpass("Confirm password: ")

        if len(password) < 12:
            print("Password must contain at least 12 characters")
            return

        if password != confirm_password:
            print("Passwords do not match")
            return

        user = User(
            email=email,
            password_hash=hash_password(password),
            role="analyst"
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        print("Demo user created successfully")
        print("User ID:", user.id)
        print("Email:", user.email)
        print("Role:", user.role)


if __name__ == "__main__":
    create_demo_user()