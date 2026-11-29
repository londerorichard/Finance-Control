from app.database.connection import get_connection
from app.schemas import UpdateCategory
from psycopg.rows import dict_row
from decimal import Decimal


def create_category(name: str, user_id: int) -> int:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO categories (name, user_id)
                VALUES (%s, %s)
                RETURNING id;
            """, (name, user_id))

            return cursor.fetchone()[0]


def update_category(
    category_id: int,
    category: UpdateCategory,
    user_id: int
) -> bool:

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE categories
                SET name = %s
                WHERE id = %s
                  AND user_id = %s
            """, (category.name, category_id, user_id))

            return cursor.rowcount > 0


def delete_category(category_id: int, user_id: int) -> bool:

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM categories
                WHERE id = %s
                AND user_id = %s
            """, (category_id, user_id))

            return cursor.rowcount > 0


def list_categories(
    user_id: int,
    page: int = 1,
    limit: int = 20
) -> list[dict]:

    if page < 1 or limit < 1:
        raise ValueError("Page and limit must be positive.")

    if limit > 100:
        raise ValueError("Limit cannot exceed 100.")

    offset = (page - 1) * limit

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM categories
                WHERE user_id = %s
                ORDER BY name, id
                LIMIT %s
                OFFSET %s
            """, (user_id, limit, offset))

            return cursor.fetchall()


def get_category_by_id(
    category_id: int,
    user_id: int
) -> dict | None:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM categories
                WHERE id = %s
                  AND user_id = %s
            """, (category_id, user_id))

            return cursor.fetchone()


def get_category_by_name(
    category_name: str,
    user_id: int
) -> dict | None:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM categories
                WHERE name = %s
                  AND user_id = %s
            """, (category_name, user_id))

            return cursor.fetchone()
        

def get_category_for_user(
    category_id: int,
    user_id: int
) -> dict | None:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM categories
                WHERE id = %s
                  AND user_id = %s
            """, (category_id, user_id))

            return cursor.fetchone()


def get_categories_above_amount(
    user_id: int,
    amount: Decimal
) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                WITH category_amount AS (
                    SELECT
                        c.id AS category_id,
                        COALESCE(c.name, 'Uncategorized') AS category_name,
                        SUM(t.amount) AS total_expenses
                    FROM transactions t
                    LEFT JOIN categories c
                        ON c.id = t.category_id
                        AND c.user_id = t.user_id
                    WHERE t.user_id = %s
                      AND t.transaction_type = 'expense'
                    GROUP BY c.id, c.name
                )

                SELECT
                    category_id,
                    category_name,
                    total_expenses
                FROM category_amount
                WHERE total_expenses >= %s
                ORDER BY total_expenses DESC;
            """, (user_id, amount))

            return cursor.fetchall()


def get_category_spending_overtime(
    user_id: int
) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    TO_CHAR(t.created_at, 'YYYY-MM') AS month,
                    COALESCE(c.name, 'Uncategorized') AS category_name,
                    SUM(t.amount) AS monthly_amount
                FROM transactions t
                LEFT JOIN categories c
                    ON c.id = t.category_id
                    AND c.user_id = t.user_id
                WHERE t.user_id = %s
                  AND t.transaction_type = 'expense'
                GROUP BY
                    TO_CHAR(t.created_at, 'YYYY-MM'),
                    c.id,
                    c.name
                ORDER BY
                    month DESC,
                    monthly_amount DESC;
            """, (user_id,))

            return cursor.fetchall()