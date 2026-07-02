from dataclasses import dataclass


@dataclass(frozen=True)
class UserCredentials:
    id: int
    username: str
    password_hash: str


@dataclass(frozen=True)
class AuthenticatedUser:
    id: int
    username: str
