from decimal import Decimal

import pytest

from app.repositories.charts_repository import (
    income_expense_chart,
    category_expenses_chart,
    monthly_balance_chart,
)

from app.repositories.user_repository import create_user
from app.repositories.categories_repository import create_category
from app.repositories.transaction_repository import create_transaction


@pytest.fixture
def test_user(db_connection):
    return create_user(
        "charts_test@example.com",
        "hashed_password"
    )


@pytest.fixture
def test_category(db_connection, test_user):
    return create_category("Food", test_user.id)


# ==========================================================================
# INCOME AND EXPENSE CHART
# ==========================================================================

def test_income_expense_chart(db_connection, test_user):
    create_transaction(
        user_id=test_user.id,
        amount=Decimal("3000.00"),
        transaction_type="income",
        description="Salary",
        category_id=None,
        account="Bank",
    )

    create_transaction(
        user_id=test_user.id,
        amount=Decimal("500.00"),
        transaction_type="expense",
        description="Rent",
        category_id=None,
        account="Bank",
    )

    with db_connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, user_id, amount, transaction_type FROM transactions"
        )
        print("TEST DATABASE:", cursor.fetchall())

    with db_connection.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM transactions WHERE user_id = %s",
            (test_user.id,)
        )
        print(cursor.fetchall())

    chart = income_expense_chart(test_user.id)

    assert chart is not None
    assert len(chart) >= 1

    # Adapt these keys to your actual repository response.
    assert chart[0]["total_income"] == Decimal("3000.00")
    assert chart[0]["total_expenses"] == Decimal("500.00")
    assert chart[0]["month"] is not None


def test_income_expense_chart_without_transactions(
    db_connection,
    test_user,
):
    chart = income_expense_chart(test_user.id)

    assert chart == []


# ==========================================================================
# CATEGORY EXPENSES CHART
# ==========================================================================

def test_category_expenses_chart(
    db_connection,
    test_user,
    test_category,
):
    create_transaction(
        user_id=test_user.id,
        amount=Decimal("150.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    create_transaction(
        user_id=test_user.id,
        amount=Decimal("50.00"),
        transaction_type="expense",
        description="Restaurant",
        category_id=test_category,
        account="Cash",
    )

    chart = category_expenses_chart(test_user.id)

    assert len(chart) == 1
    assert chart[0]["category_name"] == "Food"
    assert chart[0]["category_amount_total"] == Decimal("200.00")


def test_category_expenses_chart_without_transactions(
    db_connection,
    test_user,
):
    chart = category_expenses_chart(test_user.id)

    assert chart == []


# ==========================================================================
# MONTHLY BALANCE CHART
# ==========================================================================

def test_monthly_balance_chart(db_connection, test_user):
    create_transaction(
        user_id=test_user.id,
        amount=Decimal("3000.00"),
        transaction_type="income",
        description="Salary",
        category_id=None,
        account="Bank",
    )

    create_transaction(
        user_id=test_user.id,
        amount=Decimal("1000.00"),
        transaction_type="expense",
        description="Rent",
        category_id=None,
        account="Bank",
    )

    chart = monthly_balance_chart(test_user.id)

    assert chart is not None
    assert len(chart) >= 1

    # Adapt the key to your actual repository response.
    assert chart[0]["balance"] == Decimal("2000.00")


def test_monthly_balance_chart_without_transactions(
    db_connection,
    test_user,
):
    chart = monthly_balance_chart(test_user.id)

    assert chart == []


# ==========================================================================
# USER DATA ISOLATION
# ==========================================================================

def test_charts_are_user_specific(db_connection, test_user):
    another_user = create_user(
        "another_charts_test@example.com",
        "hashed_password"
    )

    create_transaction(
        user_id=test_user.id,
        amount=Decimal("1000.00"),
        transaction_type="income",
        description="My salary",
        category_id=None,
        account="Bank",
    )

    create_transaction(
        user_id=another_user.id,
        amount=Decimal("5000.00"),
        transaction_type="income",
        description="Other salary",
        category_id=None,
        account="Bank",
    )

    chart = income_expense_chart(test_user.id)

    assert len(chart) == 1
    assert chart[0]["total_income"] == Decimal("1000.00")