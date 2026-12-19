from datetime import date

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from app.db.postgres import SessionLocal
from app.models.user import User  # noqa: F401 — ensure users table is registered for FK resolution
from app.repositories.finance_repository import FinanceRepository


class CreateBudgetInput(BaseModel):
    amount: float = Field(description="Budget amount, must be greater than 0")
    start_date: str = Field(description="Budget start date in YYYY-MM-DD format")
    end_date: str = Field(description="Budget end date in YYYY-MM-DD format")


class UpdateBudgetInput(BaseModel):
    amount: float | None = Field(default=None, description="New total budget amount")
    add_amount: float | None = Field(default=None, description="Amount to add to existing budget")
    start_date: str | None = Field(default=None, description="New start date in YYYY-MM-DD format")
    end_date: str | None = Field(default=None, description="New end date in YYYY-MM-DD format")


def make_budget_tools(user_id: str):

    @tool(args_schema=CreateBudgetInput)
    def create_budget(
        amount: float,
        start_date: str,
        end_date: str,
    ) -> str:
        """Create a new budget for a date range. Any existing active budget will be deactivated."""
        if amount <= 0:
            return "Error: amount must be greater than 0"

        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)

        if end <= start:
            return "Error: end_date must be after start_date"

        db = SessionLocal()
        try:
            repo = FinanceRepository(db)
            budget = repo.create_budget(
                user_id=user_id,
                amount=amount,
                start_date=start,
                end_date=end,
            )

            expenses = repo.get_transactions(
                user_id=user_id,
                start_date=start,
                end_date=end,
                transaction_type="expense",
            )
            total_spent = sum(float(t.amount) for t in expenses)

            return (
                f"Budget created successfully! "
                f"ID: {budget.id}, "
                f"Amount: {budget.amount}, "
                f"Period: {start_date} to {end_date}, "
                f"Total spent so far: {total_spent}, "
                f"Remaining: {float(budget.amount) - total_spent}"
            )
        except Exception as e:
            db.rollback()
            return f"Error creating budget: {str(e)}"
        finally:
            db.close()

    @tool(args_schema=UpdateBudgetInput)
    def update_budget(
        amount: float | None = None,
        add_amount: float | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> str:
        """Update the user's active budget. Use add_amount to add more money to the existing budget, or amount to set a new total."""
        db = SessionLocal()
        try:
            repo = FinanceRepository(db)
            budget = repo.get_active_budget(user_id)
            if not budget:
                return "Error: no active budget found. Create one first."

            updates = {}
            if add_amount is not None:
                updates["amount"] = float(budget.amount) + add_amount
            if amount is not None:
                updates["amount"] = amount
            if start_date is not None:
                updates["start_date"] = date.fromisoformat(start_date)
            if end_date is not None:
                updates["end_date"] = date.fromisoformat(end_date)

            updated = repo.update_budget(budget, **updates)

            expenses = repo.get_transactions(
                user_id=user_id,
                start_date=updated.start_date,
                end_date=updated.end_date,
                transaction_type="expense",
            )
            total_spent = sum(float(t.amount) for t in expenses)

            return (
                f"Budget updated successfully! "
                f"Amount: {updated.amount}, "
                f"Period: {updated.start_date} to {updated.end_date}, "
                f"Total spent so far: {total_spent}, "
                f"Remaining: {float(updated.amount) - total_spent}"
            )
        except Exception as e:
            db.rollback()
            return f"Error updating budget: {str(e)}"
        finally:
            db.close()

    @tool
    def get_budget() -> str:
        """Get the user's current active budget."""
        db = SessionLocal()
        try:
            repo = FinanceRepository(db)
            budget = repo.get_active_budget(user_id)
            if not budget:
                return "No active budget set."

            expenses = repo.get_transactions(
                user_id=user_id,
                start_date=budget.start_date,
                end_date=budget.end_date,
                transaction_type="expense",
            )
            total_spent = sum(float(t.amount) for t in expenses)

            return (
                f"ID: {budget.id}, "
                f"Amount: {budget.amount}, "
                f"Period: {budget.start_date} to {budget.end_date}, "
                f"Total spent so far: {total_spent}, "
                f"Remaining: {float(budget.amount) - total_spent}"
            )
        except Exception as e:
            return f"Error fetching budget: {str(e)}"
        finally:
            db.close()

    return [create_budget, update_budget, get_budget]
