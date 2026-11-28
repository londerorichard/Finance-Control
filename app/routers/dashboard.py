from fastapi import APIRouter, Depends

from app.schemas import DashboardSummary, RecentTransaction, CurrentUser

from app.repositories.dashboard_repository import (
    get_dashboard_summary,
    get_recent_transactions
)

from app.auth.dependency import get_current_user


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary_endpoint(
    current_user: CurrentUser = Depends(get_current_user)
) -> DashboardSummary:

    user_id = current_user["id"]

    summary = get_dashboard_summary(user_id)

    balance = summary["total_income"] - summary["total_expenses"]

    return DashboardSummary(
        total_income=summary["total_income"],
        total_expenses=summary["total_expenses"],
        balance=balance,
        transaction_count=summary["transaction_count"]
    )


@router.get(
    "/latest-transactions",
    response_model=list[RecentTransaction]
)
def get_latest_transactions_endpoint(
    current_user: CurrentUser = Depends(get_current_user)
) -> list[RecentTransaction]:

    latest_transactions = get_recent_transactions(current_user["id"])

    return [
        RecentTransaction(**dict(transaction))
        for transaction in latest_transactions
    ]