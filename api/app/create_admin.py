import sys
from getpass import getpass

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.auth import MIN_PASSWORD, passwords
from app.db import engine
from app.models import User


def create_admin(session: Session, email: str, password: str) -> None:
    session.execute(delete(User))
    session.add(User(email=email.strip().lower(), password_hash=passwords.hash(password)))
    session.commit()


if __name__ == "__main__":
    email = input("Email: ")
    password = getpass("Password: ")
    if len(password) < MIN_PASSWORD:
        sys.exit(f"The password needs at least {MIN_PASSWORD} characters")
    if getpass("Password again: ") != password:
        sys.exit("The passwords are different")
    with Session(engine) as session:
        create_admin(session, email, password)
    print("The account is ready, all devices are logged out")
