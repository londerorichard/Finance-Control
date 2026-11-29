from psycopg.rows import dict_row
from app.database.connection import get_connection


def get_dashboard_summary(user_id: int) -> dict | None:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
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

                    COALESCE(
                        SUM(
                            CASE
                                WHEN transaction_type = 'income' THEN amount
                                WHEN transaction_type = 'expense' THEN -amount
                                ELSE 0
                            END
                        ), 0
                    ) AS balance,

                    COUNT(id) AS transaction_count

                FROM transactions
                WHERE user_id = %s;
            """, (user_id,))

            return cursor.fetchone()


def get_recent_transactions(user_id: int) -> list[dict]:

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
                    COALESCE(c.name, 'Uncategorized') AS category_name
                FROM transactions AS t
                LEFT JOIN categories AS c
                    ON t.category_id = c.id
                    AND t.user_id = c.user_id
                WHERE t.user_id = %s
                ORDER BY t.created_at DESC
                LIMIT 5;
            """, (user_id,))

            return cursor.fetchall()


# def dashboard_statistics(user_id: int) -> list[sqlite3.Row]: