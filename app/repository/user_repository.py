from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()

        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_username(self, username: str) -> User | None:
        statement = select(User).where(User.username == username)

        return self.db.scalar(statement)

    def get_by_person_id(self, person_id: int) -> User | None:
        statement = select(User).where(User.person_id == person_id)

        return self.db.scalar(statement)
