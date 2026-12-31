from getpass import getpass

from sqlalchemy import select

from app.core.database import AppSessionLocal

from app.models.user import User

from app.auth.security import hash_password


def change_demo_password():

    email = "analyst@example.com"

    password = getpass("Enter new password: ")

    confirmation = getpass("Confirm new password: ")

    if len(password) < 12:

        print("Password must contain at least 12 characters")
        return

    if password != confirmation:

        print("Passwords do not match")
        return

    with AppSessionLocal() as db:

        user = db.scalar(
            select(User).where(User.email == email)
        )

        if user is None:

            print("Demo user not found")
            return

        user.password_hash = hash_password(password)

        db.commit()

        print("Password updated successfully")


if __name__ == "__main__":

    change_demo_password()