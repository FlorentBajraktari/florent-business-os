from collections.abc import Callable
from typing import TypeVar

from sqlalchemy.exc import SQLAlchemyError

from models import db


T = TypeVar("T")


def commit_with_rollback(on_success: Callable[[], T]) -> T:
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise

    return on_success()


def rollback_on_failure(operation: Callable[[], T]) -> T:
    try:
        return operation()
    except SQLAlchemyError:
        db.session.rollback()
        raise
