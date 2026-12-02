from fastapi import APIRouter, Depends

from app.repositories.charts_repository import (
    income_expense_chart,
    category_expenses_chart,
    monthly_balance_chart
)

from app.schemas import (
    MonthlyBalance,
    MonthlyIncomeExpenses,
    CategoryExpense,
    CurrentUser
)

from app.auth.dependency import get_current_user


router = APIRouter(prefix="/charts", tags=["Charts"])


@router.get(
    "/income-expense",
    response_model=list[MonthlyIncomeExpenses]
)
def income_expense_api(
    current_user: CurrentUser = Depends(get_current_user)
) -> list[MonthlyIncomeExpenses]:

    return income_expense_chart(current_user["id"])


@router.get(
    "/category-expenses",
    response_model=list[CategoryExpense]
)
def category_expenses_api(
    current_user: CurrentUser = Depends(get_current_user)
) -> list[CategoryExpense]:

    return category_expenses_chart(current_user["id"])


@router.get(
    "/monthly-balance",
    response_model=list[MonthlyBalance]
)
def monthly_balance_api(
    current_user: CurrentUser = Depends(get_current_user)
) -> list[MonthlyBalance]:

    return monthly_balance_chart(current_user["id"])