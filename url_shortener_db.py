import config
import secrets
import security
import validators
import mysql.connector as mysql
from contextlib import contextmanager
from mysql.connector import IntegrityError
from exceptions import OopsMyFaultError, DatabaseError, URLCheckError, InputError, NonExistentURLError, \
    UnavailableURLError, SecurityError


@contextmanager
def get_data_base():
    connection = mysql.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME
    )

    cursor = connection.cursor()
    try:
        yield cursor
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

        # id                      INT PRIMARY KEY AUTO_INCREMENT,
        # user_id                 INT NOT NULL,
        # url                     VARCHAR(2048) NOT NULL,
        # short_url               VARCHAR(16) NOT NULL UNIQUE,
        # name                    VARCHAR(50) NOT NULL,
        # protected               BOOLEAN NOT NULL DEFAULT FALSE,
        # attempts                INT,
        # password                VARCHAR(50),
        #

def insert_url(user_id: int, url: str, short_url: str, name: str):
    try:
        user_id = validators.id_check(user_id, "user")

        validators.url_check(url)

        name = validators.text_check(name)

        with get_data_base() as cursor:
            cursor.execute("""
            INSERT INTO
                urls
                    (user_id, url, short_url, name)
            VALUES
                (%s, %s, %s, %s)
            """, (user_id, url, short_url, name))

            result = cursor.lastrowid
            if not result:
                raise DatabaseError()
            return True

    except IntegrityError:
        raise UnavailableURLError
    except InputError:
        raise
    except URLCheckError:
        raise
    except OopsMyFaultError:
        raise
    except Exception as e:
        raise DatabaseError(str(e))


def insert_protected_url(user_id: int, url: str, short_url: str, name: str, attempts: int | None):
    try:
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

        random_password = secrets.token_urlsafe(32)
        random_password_hash = security.hash_url_password(random_password)

        with get_data_base() as cursor:
            cursor.execute("""
            INSERT INTO
                urls
                    (user_id, url, short_url, name, protected, attempts, password_hash)
            VALUES
                (%s, %s, %s, %s, TRUE, %s, %s)
            """, (user_id, url, short_url, name, attempts, random_password_hash))

            result = cursor.lastrowid
            if not result:
                raise DatabaseError()
            return random_password

    except ValueError:
        raise InputError("Attempts should be a positive number or left blank.")
    except SecurityError:
        raise
    except IntegrityError:
        raise UnavailableURLError
    except InputError:
        raise
    except URLCheckError:
        raise
    except OopsMyFaultError:
        raise
    except Exception as e:
        raise DatabaseError(str(e))


def fetch_urls_by_user_id(user_id: int):
    try:
        user_id = validators.id_check(user_id, "user")

        with get_data_base() as cursor:
            cursor.execute("""
            SELECT
                id, url, short_url, name, protected, attempts
            FROM
                urls
            WHERE
                user_id = %s
            """, (user_id, ))

            return cursor.fetchall()

    except OopsMyFaultError:
        raise
    except InputError:
        raise
    except Exception as e:
        raise DatabaseError(str(e))


def fetch_original_by_short_url(short_url: str):
    try:
        with get_data_base() as cursor:
            cursor.execute("""
            SELECT
                url, protected
            FROM
                urls
            WHERE
                short_url = %s
            """, (short_url, ))

            result = cursor.fetchone()
            if not result:
                raise NonExistentURLError
            return result

    except NonExistentURLError:
        raise
    except OopsMyFaultError:
        raise
    except Exception as e:
        raise DatabaseError(str(e))


def fetch_original_url_password_hash_attempts(short_url: str):
    try:
        with get_data_base() as cursor:
            cursor.execute("""
            SELECT
                url, password_hash, attempts
            FROM
                urls
            WHERE
                short_url = %s AND (attempts > 0 OR attempts IS NULL)
            """, (short_url, ))

            result = cursor.fetchone()
            if not result:
                raise NonExistentURLError("This short URL doesn't exist any more.")
            return result

    except NonExistentURLError:
        raise
    except OopsMyFaultError:
        raise
    except Exception as e:
        raise DatabaseError(str(e))


def subtract_attempt(short_url: str):
    try:
        with get_data_base() as cursor:
            cursor.execute("""
            UPDATE
                urls
            SET
                attempts = attempts -1
            WHERE
                short_url = %s
            """, (short_url, ))

            cursor.execute("""
            DELETE
            FROM
                urls
            WHERE
                short_url = %s AND attempts = 0
            """, (short_url, ))

            return True

    except NonExistentURLError:
        raise
    except OopsMyFaultError:
        raise
    except Exception as e:
        raise DatabaseError(str(e))


def delete_url(user_id: int, url_id: int):
    try:
        user_id = validators.id_check(user_id, "user")
        url_id = validators.id_check(url_id, "URL")

        with get_data_base() as cursor:
            cursor.execute("""
            DELETE
            FROM
                urls
            WHERE
                id = %s AND user_id = %s
            """, (url_id, user_id))

            if cursor.rowcount == 0:
                raise InputError("Non existent URL provided")

        return True

    except OopsMyFaultError:
        raise
    except InputError:
        raise
    except Exception as e:
        raise DatabaseError(str(e))


def erase_user_data(user_id: int):
    try:
        user_id = validators.id_check(user_id, "user")

        with get_data_base() as cursor:
            cursor.execute("""
            DELETE
            FROM
                urls
            WHERE
                user_id = %s
            """, (user_id, ))

        return True

    except OopsMyFaultError:
        raise
    except InputError:
        raise
    except Exception as e:
        raise DatabaseError(str(e))

