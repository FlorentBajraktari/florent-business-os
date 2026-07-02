from typing import Optional

from application.auth.ports import PasswordService, UserCredentialsRepository
from domain.auth.entities import AuthenticatedUser


class AuthenticateUserUseCase:
    def __init__(
        self,
        user_repository: UserCredentialsRepository,
        password_service: PasswordService,
    ) -> None:
        self._user_repository = user_repository
        self._password_service = password_service

    def execute(self, username: str, password: str) -> Optional[AuthenticatedUser]:
        normalized_username = username.strip()
        if not normalized_username or not password:
            return None

        user = self._user_repository.find_by_username(normalized_username)
        if not user:
            return None

        if not self._password_service.verify(password, user.password_hash):
            return None

        return AuthenticatedUser(id=user.id, username=user.username)
