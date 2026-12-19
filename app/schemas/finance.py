from pydantic import BaseModel


class TransactionItem(BaseModel):
    id: str
    amount: float
    transaction_type: str
    category: str
    description: str | None
    transaction_date: str
    created_at: str | None = None


class TransactionListResponse(BaseModel):
    transactions: list[TransactionItem]


class BudgetResponse(BaseModel):
    id: str
    amount: float
    spent: float
    remaining: float
    start_date: str
    end_date: str


class DashboardResponse(BaseModel):
    month_income: float
    month_expense: float
    balance: float
    transaction_count: int
    budget: BudgetResponse | None
