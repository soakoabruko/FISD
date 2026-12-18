import sqlite3


class EmailTakenError(Exception):
    pass


class UserRepository:
    def __init__(self, connection):
        self.connection = connection

    def get_by_id(self, user_id):
        return self.connection.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()

    def get_by_email(self, email):
        return self.connection.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

    def create(self, username, email, password_hash):
        try:
            cursor = self.connection.execute(
                """
                    INSERT INTO users (
                        username,
                        email,
                        password_hash
                    ) VALUES (?, ?, ?)
                """,
                (username, email, password_hash),
            )
        except sqlite3.IntegrityError as error:
            if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
                raise EmailTakenError(username) from error
            raise

        return cursor.lastrowid