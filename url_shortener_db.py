import config
import validators
import mysql.connector as mysql
from contextlib import contextmanager
from mysql.connector import IntegrityError
from exceptions import OopsMyFaultError, DatabaseError, URLCheckError, InputError, NonExistentURLError, UnavailableURLError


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


def insert_url(user_id: int, url: str, short_url: str):
    try:
        user_id = validators.id_check(user_id, "user")

        validators.url_check(url)

        with get_data_base() as cursor:
            cursor.execute("""
            INSERT INTO
                urls
                    (user_id, url, short_url)
            VALUES
                (%s, %s, %s)
            """, (user_id, url, short_url))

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


def fetch_urls_by_user_id(user_id: int):
    try:
        user_id = validators.id_check(user_id, "user")

        with get_data_base() as cursor:
            cursor.execute("""
            SELECT
                id, url, short_url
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
                url
            FROM
                urls
            WHERE
                short_url = %s
            """, (short_url, ))

            original_url = cursor.fetchone()
            if not original_url:
                raise NonExistentURLError
            return original_url[0]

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


if __name__ == "__main__":
    create_tables()
