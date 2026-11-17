import config
import secrets
import url_shortener_db
import validators
from exceptions import UnavailableURLError, DatabaseError, InputError


def create_short_url(user_id: int, url: str, name: str):
    user_id = validators.id_check(user_id, "user")

    validators.url_check(url)

    name = validators.text_check(name)

    for i in range(10):
        try:
            short_url = secrets.token_urlsafe(6)
            url_shortener_db.insert_url(user_id, url, short_url, name)
            return True

        except UnavailableURLError:
            continue
    raise DatabaseError("Could not create short url.")


def create_protected_short_url(user_id: int, url: str, name: str, attempts: int | None):
    user_id = validators.id_check(user_id, "user")

    validators.url_check(url)

    name = validators.text_check(name)

    if attempts is not None:
        if isinstance(attempts, str) and attempts.strip() == "":
            attempts = None
        else:
            try:
                attempts = int(attempts)
                if attempts == 0:
                    attempts = None
            except ValueError:
                raise InputError("attempts must be positive number or unlimited.")

    for i in range(10):
        try:
            short_url = secrets.token_urlsafe(6)
            url_password = url_shortener_db.insert_protected_url(user_id, url, short_url, name, attempts)
            return url_password

        except UnavailableURLError:
            continue
    raise DatabaseError("Could not create short url.")


def display_urls(user_id: str):
    results = url_shortener_db.fetch_urls_by_user_id(user_id)
    if not results:
        return []

    final_url_data = []
    for result in results:
        short_url = result[2]
        short_url = f"{config.ACTIVE_DOMAIN}{short_url}"
        final_url_data.append([result[0], result[1], short_url, result[3], result[4], result[5]])
    return final_url_data
