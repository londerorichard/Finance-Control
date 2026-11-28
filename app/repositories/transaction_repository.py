from app.database.connection import get_connection
from app.schemas import TransactionType
from datetime import datetime
import sqlite3


def create_transaction(
    user_id: int,
    amount: float,
    transaction_type: TransactionType,
    description: str | None,
    category_id: int | None,
    account: str
) -> int | None:

    connection = get_connection()

    try:
        with connection:
            cursor = connection.cursor()

            created_at = datetime.now().isoformat()

            cursor.execute(
                """
                INSERT INTO transactions (
                    user_id,
                    amount,
                    transaction_type,
                    description,
                    created_at,
                    category_id,
                    account
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    amount,
                    transaction_type.value,
                    description,
                    created_at,
                    category_id,
                    account
                )
            )

            return cursor.lastrowid

    finally:
        connection.close()


def list_transactions(
    user_id: int,
    page: int = 1,
    limit: int = 20
) -> list[sqlite3.Row]:

    connection = get_connection()

    try:
        cursor = connection.cursor()

        offset = (page - 1) * limit

        cursor.execute(
            """
            SELECT *
            FROM transactions
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            OFFSET ?
            """,
            (user_id, limit, offset)
        )

        return cursor.fetchall()

    finally:
        connection.close()


def calculate_balance(user_id: int) -> float:

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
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
            WHERE user_id = ?
            """,
            (user_id,)
        )

        result = cursor.fetchone()

        return result["balance"]

    finally:
        connection.close()


def get_single_transaction(
    user_id: int,
    transaction_id: int
) -> sqlite3.Row | None:

    connection = get_connection()

    try:
        cursor = connection.cursor()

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
            WHERE t.user_id = ?
            AND t.id = ?
        """, (user_id, transaction_id))

        return cursor.fetchone()

    finally:
        connection.close()


def get_transaction_after_date(
    user_id: int,
    date: datetime
) -> list[sqlite3.Row]:

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM transactions
            WHERE created_at >= ?
            AND user_id = ?
            ORDER BY created_at ASC
        """, (date.isoformat(), user_id))

        return cursor.fetchall()

    finally:
        connection.close()


def get_transactions_between_dates(
    user_id: int,
    start_date: datetime,
    end_date: datetime
) -> list[sqlite3.Row]:

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM transactions
            WHERE created_at >= ?
            AND created_at < ?
            AND user_id = ?
            ORDER BY created_at ASC
        """, (start_date.isoformat(), end_date.isoformat(), user_id))

        return cursor.fetchall()

    finally:
        connection.close()


def get_recent_transactions(user_id: int) -> list[sqlite3.Row]:

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM transactions
            WHERE created_at >= date('now', '-7 days')
                AND user_id = ?
            ORDER BY created_at DESC
        """, (user_id,))

        return cursor.fetchall()

    finally:
        connection.close()


def get_transaction_dates(user_id: int) -> list[sqlite3.Row]:

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                amount,
                created_at,
                strftime('%Y', created_at) AS year,
                strftime('%m', created_at) AS month
            FROM transactions
            WHERE user_id = ?
        """, (user_id,))

        return cursor.fetchall()

    finally:
        connection.close()


def update_transaction(
    user_id: int,
    transaction_id: int,
    amount: float,
    transaction_type: TransactionType,
    description: str | None,
    category_id: int | None,
    account: str
) -> sqlite3.Row | None:

    connection = get_connection()

    try:
        with connection:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE transactions
                SET
                    amount = ?,
                    transaction_type = ?,
                    description = ?,
                    category_id = ?,
                    account = ?
                WHERE user_id = ?
                AND id = ?
            """, (
                amount,
                transaction_type.value,
                description,
                category_id,
                account,
                user_id,
                transaction_id
            ))

            cursor.execute("""
                SELECT *
                FROM transactions
                WHERE user_id = ?
                AND id = ?
            """, (user_id, transaction_id))

            return cursor.fetchone()

    finally:
        connection.close()


def delete_transaction(
    user_id: int,
    transaction_id: int
) -> bool:

    connection = get_connection()

    try:
        with connection:
            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM transactions
                WHERE user_id = ?
                AND id = ?
            """, (user_id, transaction_id))

            return cursor.rowcount > 0

    finally:
        connection.close()


def get_transaction_by_type(
    user_id: int,
    transaction_type: TransactionType
) -> list[sqlite3.Row]:

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM transactions
            WHERE user_id = ?
            AND transaction_type = ?
        """, (user_id, transaction_type.value))

        return cursor.fetchall()

    finally:
        connection.close()


def get_transaction_by_category(
    user_id: int,
    category_name: str
) -> list[sqlite3.Row]:

    connection = get_connection()

    try:
        cursor = connection.cursor()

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
            WHERE t.user_id = ?
                AND c.name = ?
            ORDER BY t.created_at DESC
        """, (user_id, category_name))

        return cursor.fetchall()

    finally:
        connection.close()