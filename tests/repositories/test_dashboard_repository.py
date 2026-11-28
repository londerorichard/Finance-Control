from decimal import Decimal

import pytest

from app.repositories.dashboard_repository import (
    get_dashboard_summary,
    get_recent_transactions,
)

from app.repositories.user_repository import create_user
from app.repositories.transaction_repository import create_transaction
from app.repositories.categories_repository import create_category


@pytest.fixture
def test_user(db_connection):
    return create_user(
        "dashboard_test@example.com",
        "hashed_password"
    )


@pytest.fixture
def test_category(db_connection, test_user):
    return create_category("Food", test_user.id)


# ==========================================================================
# DASHBOARD SUMMARY
# ==========================================================================

def test_dashboard_summary(
    db_connection,
    test_user,
):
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

    summary = get_dashboard_summary(test_user.id)

    assert summary is not None
    assert summary["total_income"] == Decimal("3000.00")
    assert summary["total_expenses"] == Decimal("500.00")
    assert summary["balance"] == Decimal("2500.00")


def test_dashboard_summary_without_transactions(
    db_connection,
    test_user,
):
    summary = get_dashboard_summary(test_user.id)

    assert summary is not None
    assert summary["total_income"] == Decimal("0")
    assert summary["total_expenses"] == Decimal("0")
    assert summary["balance"] == Decimal("0")


def test_dashboard_summary_is_user_specific(
    db_connection,
    test_user,
):
    another_user = create_user(
        "another_dashboard_test@example.com",
        "hashed_password"
    )

    create_transaction(
        user_id=test_user.id,
        amount=Decimal("1000.00"),
        transaction_type="income",
        description="Salary",
        category_id=None,
        account="Bank",
    )

    create_transaction(
        user_id=another_user.id,
        amount=Decimal("5000.00"),
        transaction_type="income",
        description="Another salary",
        category_id=None,
        account="Bank",
    )

    summary = get_dashboard_summary(test_user.id)

    assert summary["total_income"] == Decimal("1000.00")
    assert summary["total_expenses"] == Decimal("0")
    assert summary["balance"] == Decimal("1000.00")


# ==========================================================================
# RECENT TRANSACTIONS
# ==========================================================================

def test_get_recent_transactions(
    db_connection,
    test_user,
    test_category,
):
    create_transaction(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        transaction_type="expense",
        description="Groceries",
        category_id=test_category,
        account="Cash",
    )

    transactions = get_recent_transactions(test_user.id)

    assert len(transactions) == 1
    assert transactions[0]["description"] == "Groceries"


def test_recent_transactions_without_data(
    db_connection,
    test_user,
):
    transactions = get_recent_transactions(test_user.id)

    assert transactions == []


def test_recent_transactions_are_user_specific(
    db_connection,
    test_user,
):
    another_user = create_user(
        "another_recent_test@example.com",
        "hashed_password"
    )

    create_transaction(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        transaction_type="expense",
        description="My transaction",
        category_id=None,
        account="Cash",
    )

    create_transaction(
        user_id=another_user.id,
        amount=Decimal("200.00"),
        transaction_type="expense",
        description="Other transaction",
        category_id=None,
        account="Cash",
    )

    transactions = get_recent_transactions(test_user.id)

    assert len(transactions) == 1
    assert transactions[0]["description"] == "My transaction"