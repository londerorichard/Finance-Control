from app.database.connection import get_connection
from psycopg.rows import dict_row

# create_goal,
#     get_goal_by_id,
#     get_goals_by_user,
#     update_goal,
#     delete_goal,
#     get_goal_progress,

def get_goal_process(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    id,
                    goal_name,
                    target_amount,
                    current_amount,
                    deadline,
                    (
                        current_amount / NULLIF(target_amount, 0)
                    ) * 100 AS completion_percentage
                FROM goals
                WHERE user_id = %s
                ORDER BY completion_percentage DESC;
            """, (user_id,))

            return cursor.fetchall()


def get_completed_goals(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    id,
                    goal_name,
                    target_amount,
                    current_amount,
                    deadline
                FROM goals
                WHERE user_id = %s
                  AND current_amount >= target_amount
                ORDER BY current_amount DESC;
            """, (user_id,))

            return cursor.fetchall()


def get_ongoing_goals(user_id: int) -> list[dict]:

    with get_connection() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT
                    id,
                    goal_name,
                    target_amount,
                    current_amount,
                    deadline
                FROM goals
                WHERE user_id = %s
                  AND current_amount < target_amount
                ORDER BY
                    deadline ASC NULLS LAST;
            """, (user_id,))

            return cursor.fetchall()