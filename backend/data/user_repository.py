from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from data.tables import UserRow


class UsernameTakenError(Exception):
    """Ya existe una cuenta con ese nombre de usuario."""


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, user_id: str) -> UserRow | None:
        return self.session.get(UserRow, user_id)

    def get_by_username(self, username: str) -> UserRow | None:
        return self.session.scalars(select(UserRow).where(UserRow.username == username)).first()

    def add(self, user: UserRow) -> UserRow:
        try:
            self.session.add(user)
            self.session.commit()
        except IntegrityError as e:
            self.session.rollback()
            raise UsernameTakenError(user.username) from e
        return user

    def save(self) -> None:
        self.session.commit()
