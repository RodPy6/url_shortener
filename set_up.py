import secrets
import mysql.connector as mysql
from contextlib import contextmanager


@contextmanager
def get_data_base(user: str, password: str, database: str):
    connection = mysql.connect(
        host="localhost",
        user=user,
        password=password,
        database=database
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


def create_tables(user:str, password:str, database:str, auth_database: str):
    with get_data_base(user, password, database) as cursor:
        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS urls(

        id                      INT PRIMARY KEY AUTO_INCREMENT,
        user_id                 INT NOT NULL,
        url                     VARCHAR(2048) NOT NULL,
        short_url               VARCHAR(16) NOT NULL UNIQUE,
        name                    VARCHAR(50) NOT NULL,
        protected               BOOLEAN NOT NULL DEFAULT FALSE,
        attempts                INT,
        password_hash           VARCHAR(150),

        FOREIGN KEY(user_id) REFERENCES {auth_database}.users(id) ON DELETE CASCADE
        )
        """)

    return True


def execution():
    connection = mysql.connect(user="root", unix_socket="/run/mysqld/mysqld.sock")
    db_name = input("Enter desired database name: ")
    db_user = input("Enter desired database user name: ")
    auth_db_name = input("Enter the name of auth database(must exist already): ")
    password = secrets.token_urlsafe(32)

    try:
        cursor = connection.cursor()
        cursor.execute(f"""CREATE DATABASE IF NOT EXISTS {db_name}""")
        cursor.execute(f"""CREATE USER IF NOT EXISTS {db_user}@'localhost' IDENTIFIED BY '{password}'""")
        cursor.execute(f"""GRANT ALL PRIVILEGES ON {db_name}.* TO '{db_user}'@'localhost'""")
        cursor.execute(f"""GRANT REFERENCES ON {auth_db_name}.users TO '{db_user}'@'localhost'""")
    finally:
        connection.close()


    print(f"CREDENTIALS:\nDatabase Name: {db_name}\nDatabase User: {db_user}\nPassword: {password}")
    print("Make sure to add all the data to environment variables")
    print("After installing the application successfully, it is suggested you delete set_up.py so no SQL f str remains")
    print("Creating tables...")

    try:
        create_tables(db_user, password, db_name, auth_db_name)
        print("Tables created! 👏🏻👏🏻👏🏻\nApplication is ready to use.🥳🎉")
        return True
    except Exception as e:
        print(f"🥲\nTable creation failed: {e}")
        return False


if __name__ == "__main__":
    execution()
