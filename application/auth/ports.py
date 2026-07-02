from typing import Optional, Protocol

from domain.auth.entities import UserCredentials


class UserCredentialsRepository(Protocol):
    def find_by_username(self, username: str) -> Optional[UserCredentials]:
        ...


class PasswordService(Protocol):
    def verify(self, password: str, password_hash: str) -> bool:
        ...
