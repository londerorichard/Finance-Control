from app.database.connection import get_connection
from psycopg.rows import dict_row

def income_expense_chart(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    TO_CHAR(created_at, 'YYYY-MM') AS month,
                    SUM(
                        CASE
                            WHEN transaction_type = 'income' THEN amount
                            ELSE 0
                        END
                    ) AS total_income,
                    SUM(
                        CASE
                            WHEN transaction_type = 'expense' THEN amount
                            ELSE 0
                        END
                    ) AS total_expenses
                FROM transactions
                WHERE user_id = %s
                GROUP BY DATE_TRUNC('month', created_at)
                ORDER BY DATE_TRUNC('month', created_at) DESC;
            """, (user_id,))

            return cursor.fetchall() 


def category_expenses_chart(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    c.name AS category_name,
                    COALESCE(
                        SUM(
                            CASE
                                WHEN t.transaction_type = 'expense'
                                THEN t.amount
                                ELSE 0
                            END
                        ),
                        0
                    ) AS category_amount_total
                FROM categories c
                LEFT JOIN transactions t
                    ON c.id = t.category_id
                    AND t.user_id = %s
                WHERE c.user_id = %s
                GROUP BY c.id, c.name
                ORDER BY category_amount_total DESC;
            """, (user_id, user_id))

            return cursor.fetchall()

def monthly_balance_chart(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                WITH balance AS (
                    SELECT
                        DATE_TRUNC('month', created_at) AS month,
                        SUM(
                            CASE
                                WHEN transaction_type = 'expense' THEN amount
                                ELSE 0
                            END
                        ) AS monthly_expense,
                        SUM(
                            CASE
                                WHEN transaction_type = 'income' THEN amount
                                ELSE 0
                            END
                        ) AS monthly_income
                    FROM transactions
                    WHERE user_id = %s
                    GROUP BY DATE_TRUNC('month', created_at)
                )

                SELECT
                    TO_CHAR(month, 'YYYY-MM') AS month,
                    monthly_income,
                    monthly_expense,
                    monthly_income - monthly_expense AS balance
                FROM balance
                ORDER BY month DESC;
            """, (user_id,))

            return cursor.fetchall()