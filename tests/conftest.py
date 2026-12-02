import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import get_connection
from app.database.setup import create_tables

import app.repositories.user_repository as user_repository
import app.repositories.transaction_repository as transaction_repository
import app.repositories.categories_repository as category_repository
import app.repositories.goal_repository as goal_repository
import app.repositories.charts_repository as charts_repository
import app.repositories.dashboard_repository as dashboard_repository


TEST_DB_NAME = "finance_test_db"


# ==========================================================
# CLEANUP
# ==========================================================

@pytest.fixture(autouse=True)
def clean_test_database(test_db):
    with get_connection(TEST_DB_NAME) as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                TRUNCATE TABLE
                    transactions,
                    goals,
                    categories,
                    users
                RESTART IDENTITY CASCADE;
            """)


# ==========================================================================
# DATABASE FIXTURES
# ==========================================================================

@pytest.fixture(scope="session")
def test_db():
    """
    Prepare the PostgreSQL test database.
    """

    create_tables(TEST_DB_NAME)

    yield


@pytest.fixture
def db_connection(test_db):
    """
    Provide a connection to the test database.
    """

    connection = get_connection(TEST_DB_NAME)

    yield connection

    connection.close()


# ==========================================================================
# REPOSITORY CONNECTION FIXTURES
# ==========================================================================

@pytest.fixture(autouse=True)
def test_repository_db(monkeypatch):
    """
    Redirect repository connections to the test database.
    """

    def get_test_connection():
        return get_connection(TEST_DB_NAME)

    repositories = [
        user_repository,
        transaction_repository,
        category_repository,
        goal_repository,
        charts_repository,
        dashboard_repository,
    ]

    for repository in repositories:
        monkeypatch.setattr(
            repository,
            "get_connection",
            get_test_connection
        )


# ==========================================================================
# FASTAPI CLIENT FIXTURE
# ==========================================================================

@pytest.fixture
def client(test_db, test_repository_db):
    """
    Provide a TestClient for API integration tests.
    """

    with TestClient(app) as test_client:
        yield test_client