import bcrypt
from exceptions import SecurityError, InputError


def hash_url_password(random_password: str):
    try:
        hashed_password = bcrypt.hashpw(random_password.encode(), bcrypt.gensalt()).decode()
        return hashed_password
    except Exception as e:
        raise SecurityError(str(e))


def password_check(input_password: str, stored_hash: str):
    try:
        if not bcrypt.checkpw(input_password.encode(), stored_hash.encode()):
            raise InputError("Wrong password.⛔️")
        return True
    except InputError:
        raise
    except Exception as e:
        raise SecurityError(str(e))

