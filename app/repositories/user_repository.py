from app.database.connection import get_connection
from app.schemas import UserResponse
from psycopg.rows import dict_row


def email_exists(email: str) -> bool:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT 1
                FROM users
                WHERE email = %s
            """, (email,))

            return cursor.fetchone() is not None


def get_user_by_email(email: str) -> dict | None:
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM users
                WHERE email = %s
            """, (email,))

            return cursor.fetchone()


def create_user(email: str, password_hash: str) -> UserResponse:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO users (email, password_hash)
                VALUES (%s, %s)
                RETURNING id, email;
            """, (email, password_hash))

            user = cursor.fetchone()

            return UserResponse(
                id=user[0],
                email=user[1]
            )


def get_user_by_id(user_id: int) -> dict | None:
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM users
                WHERE id = %s
            """, (user_id,))

            return cursor.fetchone()


def get_user_by_google_id(google_id: str) -> dict | None:
    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM users
                WHERE google_id = %s
            """, (google_id,))

            return cursor.fetchone()


def create_google_user(
    email: str,
    google_id: str
) -> dict:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                INSERT INTO users (email, google_id)
                VALUES (%s, %s)
                RETURNING id, email, google_id, created_at;
            """, (email, google_id))

            return cursor.fetchone()


def update_user_profile(
    user_id: int,
    email: str
) -> dict | None:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                UPDATE users
                SET email = %s
                WHERE id = %s
                RETURNING *;
            """, (email, user_id))

            return cursor.fetchone()


def delete_user_account(user_id: int) -> bool:

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM users
                WHERE id = %s;
            """, (user_id,))

            return cursor.rowcount > 0


def change_password(user_id: int, password_hash: str) -> bool:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE users
                SET password_hash = %s
                WHERE id = %s;
            """, (password_hash, user_id))

            return cursor.rowcount > 0
        

def update_password_hash(user_id: int, password_hash: str) -> bool:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE users
                SET password_hash = %s
                WHERE id = %s;
            """, (password_hash, user_id))

            return cursor.rowcount > 0