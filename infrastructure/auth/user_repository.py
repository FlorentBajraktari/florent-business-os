from typing import Optional

from domain.auth.entities import UserCredentials
from models import User


class SqlAlchemyUserRepository:
    def find_by_username(self, username: str) -> Optional[UserCredentials]:
        user = User.query.filter_by(username=username).first()
        if not user:
            return None

        return UserCredentials(
            id=user.id,
            username=user.username,
            password_hash=user.password_hash,
        )
