from datetime import date

from sqlalchemy.orm import Session

from app.repositories.finance_repository import FinanceRepository
from app.schemas.finance import BudgetResponse, DashboardResponse, TransactionItem, TransactionListResponse


class FinanceService:
    def __init__(self, db: Session):
        self.repo = FinanceRepository(db)

    def get_dashboard(self, user_id: str) -> DashboardResponse:
        budget = self.repo.get_active_budget(user_id)

        today = date.today()
        month_start = today.replace(day=1)
        month_transactions = self.repo.get_transactions(
            user_id=user_id,
            start_date=month_start,
            end_date=today,
        )

        month_income = sum(float(t.amount) for t in month_transactions if t.transaction_type == "income")
        month_expense = sum(float(t.amount) for t in month_transactions if t.transaction_type == "expense")

        budget_data = None
        if budget:
            budget_data = BudgetResponse(
                id=str(budget.id),
                amount=float(budget.amount),
                spent=month_expense,
                remaining=float(budget.amount) - month_expense,
                start_date=budget.start_date.isoformat(),
                end_date=budget.end_date.isoformat(),
            )

        return DashboardResponse(
            month_income=month_income,
            month_expense=month_expense,
            balance=month_income - month_expense,
            transaction_count=len(month_transactions),
            budget=budget_data,
        )

    def _to_transaction_item(self, t) -> TransactionItem:
        return TransactionItem(
            id=str(t.id),
            amount=float(t.amount),
            transaction_type=t.transaction_type,
            category=t.category,
            description=t.description,
            transaction_date=t.transaction_date.isoformat(),
            created_at=t.created_at.isoformat() if t.created_at else None,
        )

    def get_transactions(self, user_id: str) -> TransactionListResponse:
        transactions = self.repo.get_transactions(user_id=user_id)
        return TransactionListResponse(
            transactions=[self._to_transaction_item(t) for t in transactions]
        )
