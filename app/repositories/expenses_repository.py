from app.database.connection import get_connection
from psycopg.rows import dict_row


def get_expenses_by_months(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    TO_CHAR(
                        created_at AT TIME ZONE 'America/Sao_Paulo',
                        'YYYY-MM'
                    ) AS month,
                    SUM(amount) AS total_expenses
                FROM transactions
                WHERE transaction_type = 'expense'
                  AND user_id = %s
                GROUP BY DATE_TRUNC(
                    'month',
                    created_at AT TIME ZONE 'America/Sao_Paulo'
                )
                ORDER BY month;
            """, (user_id,))

            return cursor.fetchall()
        

def get_largest_expense_by_category(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    c.id AS category_id,
                    c.name AS category_name,
                    MAX(t.amount) AS largest_category_expense
                FROM categories c
                INNER JOIN transactions t
                    ON c.id = t.category_id
                    AND c.user_id = t.user_id
                WHERE c.user_id = %s
                  AND t.transaction_type = 'expense'
                GROUP BY c.id, c.name
                ORDER BY largest_category_expense DESC;
            """, (user_id,))

            return cursor.fetchall()


def identify_unusual_spending(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    t.id,
                    t.amount,
                    t.description,
                    t.created_at,
                    t.category_id
                FROM transactions t
                WHERE t.transaction_type = 'expense'
                  AND t.user_id = %s
                  AND t.amount > 2 * (
                      SELECT AVG(t2.amount)
                      FROM transactions t2
                      WHERE t2.transaction_type = 'expense'
                        AND t2.user_id = %s
                  )
                ORDER BY t.amount DESC;
            """, (user_id, user_id))

            return cursor.fetchall()