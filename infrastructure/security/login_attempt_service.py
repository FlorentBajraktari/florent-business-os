from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass
class _AttemptState:
    count: int = 0
    blocked_until: datetime | None = None


class InMemoryLoginAttemptService:
    def __init__(self, *, max_attempts: int, lockout_seconds: int) -> None:
        self._max_attempts = max_attempts
        self._lockout_seconds = lockout_seconds
        self._attempts: dict[str, _AttemptState] = {}

    def is_blocked(self, key: str) -> bool:
        state = self._attempts.get(key)
        if not state or not state.blocked_until:
            return False

        if self._now() >= state.blocked_until:
            self._attempts.pop(key, None)
            return False

        return True

    def record_failure(self, key: str) -> None:
        state = self._attempts.setdefault(key, _AttemptState())
        state.count += 1
        if state.count >= self._max_attempts:
            state.blocked_until = self._now() + timedelta(seconds=self._lockout_seconds)

    def reset(self, key: str) -> None:
        self._attempts.pop(key, None)

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)
