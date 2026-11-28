from app.database.connection import get_connection
import sqlite3


def get_dashboard_summary(user_id: int) -> sqlite3.Row | None:

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT 
                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'expense'
                            THEN amount
                            ELSE 0
                        END
                    ), 0
                ) AS total_expenses,

                COALESCE(
                    SUM(
                        CASE
                            WHEN transaction_type = 'income'
                            THEN amount
                            ELSE 0
                        END
                    ), 0
                ) AS total_income,

                COUNT(id) AS transaction_count

            FROM transactions
            WHERE user_id = ?
        """, (user_id,))

        return cursor.fetchone()

    finally:
        connection.close()


def get_recent_transactions(user_id: int) -> list[sqlite3.Row]:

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
                COALESCE(c.name, 'Uncategorized') AS category_name
            FROM transactions AS t
            LEFT JOIN categories AS c
                ON t.category_id = c.id
                AND t.user_id = c.user_id
            WHERE t.user_id = ?
            ORDER BY t.created_at DESC
            LIMIT 5
        """, (user_id,))

        return cursor.fetchall()

    finally:
        connection.close()


# def dashboard_statistics(user_id: int) -> list[sqlite3.Row]: