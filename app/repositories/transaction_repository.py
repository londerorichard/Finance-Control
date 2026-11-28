from app.database.connection import get_connection
from app.schemas import TransactionType

from psycopg.rows import dict_row

from datetime import datetime, timedelta
from decimal import Decimal


def create_transaction(
    user_id: int,
    amount: Decimal,
    transaction_type: TransactionType,
    description: str | None,
    category_id: int | None,
    account: str
) -> int:

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO transactions (
                    user_id,
                    amount,
                    transaction_type,
                    description,
                    category_id,
                    account
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id;
            """, (
                user_id,
                amount,
                transaction_type.value,
                description,
                category_id,
                account
            ))

            return cursor.fetchone()[0]


def list_transactions(
    user_id: int,
    page: int = 1,
    limit: int = 20
) -> list[dict]:

    if page < 1 or limit < 1 or limit > 100:
        raise ValueError("Invalid pagination parameters.")

    offset = (page - 1) * limit

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM transactions
                WHERE user_id = %s
                ORDER BY created_at DESC, id DESC
                LIMIT %s
                OFFSET %s;
            """, (user_id, limit, offset))

            return cursor.fetchall()


def calculate_balance(user_id: int) -> Decimal:

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    COALESCE(
                        SUM(
                            CASE
                                WHEN transaction_type = 'income'
                                    THEN amount
                                WHEN transaction_type = 'expense'
                                    THEN -amount
                                ELSE 0
                            END
                        ),
                        0
                    ) AS balance
                FROM transactions
                WHERE user_id = %s;
            """, (user_id,))

            return cursor.fetchone()[0]


def get_single_transaction(
    user_id: int,
    transaction_id: int
) -> dict | None:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    t.id,
                    t.amount,
                    t.transaction_type,
                    t.description,
                    t.created_at,
                    t.category_id,
                    c.name AS category_name
                FROM transactions t
                LEFT JOIN categories c
                    ON t.category_id = c.id
                    AND t.user_id = c.user_id
                WHERE t.user_id = %s
                  AND t.id = %s;
            """, (user_id, transaction_id))

            return cursor.fetchone()


def get_transaction_after_date(
    user_id: int,
    date: datetime
) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM transactions
                WHERE created_at >= %s
                  AND user_id = %s
                ORDER BY created_at ASC;
            """, (date, user_id))

            return cursor.fetchall()


def get_transactions_between_dates(
    user_id: int,
    start_date: datetime,
    end_date: datetime
) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM transactions
                WHERE created_at >= %s
                  AND created_at < %s
                  AND user_id = %s
                ORDER BY created_at ASC;
            """, (start_date, end_date, user_id))

            return cursor.fetchall()


def get_recent_transactions(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM transactions
                WHERE created_at >= CURRENT_TIMESTAMP - INTERVAL '7 days'
                  AND user_id = %s
                ORDER BY created_at DESC;
            """, (user_id,))

            return cursor.fetchall()


def get_transaction_dates(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    id,
                    amount,
                    created_at,
                    EXTRACT(YEAR FROM created_at)::INTEGER AS year,
                    EXTRACT(MONTH FROM created_at)::INTEGER AS month
                FROM transactions
                WHERE user_id = %s;
            """, (user_id,))

            return cursor.fetchall()


def update_transaction(
    user_id: int,
    transaction_id: int,
    amount: Decimal,
    transaction_type: TransactionType,
    description: str | None,
    category_id: int | None,
    account: str
) -> dict | None:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                UPDATE transactions
                SET
                    amount = %s,
                    transaction_type = %s,
                    description = %s,
                    category_id = %s,
                    account = %s
                WHERE user_id = %s
                  AND id = %s
                RETURNING *;
            """, (
                amount,
                transaction_type.value,
                description,
                category_id,
                account,
                user_id,
                transaction_id
            ))

            return cursor.fetchone()


def delete_transaction(
    user_id: int,
    transaction_id: int
) -> bool:

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM transactions
                WHERE user_id = %s
                  AND id = %s;
            """, (user_id, transaction_id))

            return cursor.rowcount > 0
        

def get_transaction_by_type(
    user_id: int,
    transaction_type: TransactionType
) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM transactions
                WHERE user_id = %s
                  AND transaction_type = %s
                ORDER BY created_at DESC;
            """, (user_id, transaction_type.value))

            return cursor.fetchall()


def get_transaction_by_category(
    user_id: int,
    category_name: str
) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    t.id,
                    t.amount,
                    t.transaction_type,
                    t.description,
                    t.created_at,
                    t.account,
                    t.category_id,
                    c.name AS category_name
                FROM transactions t
                LEFT JOIN categories c
                    ON t.category_id = c.id
                    AND c.user_id = t.user_id
                WHERE t.user_id = %s
                  AND c.name = %s
                ORDER BY t.created_at DESC;
            """, (user_id, category_name))

            return cursor.fetchall()