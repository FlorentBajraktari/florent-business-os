from werkzeug.security import check_password_hash


class WerkzeugPasswordService:
    def verify(self, password: str, password_hash: str) -> bool:
        return check_password_hash(password_hash, password)
