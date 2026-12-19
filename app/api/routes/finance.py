from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_auth_user
from app.db.postgres import get_db
from app.schemas.auth import AuthUser
from app.schemas.finance import DashboardResponse, TransactionListResponse
from app.services.finance_service import FinanceService

router = APIRouter(prefix="/finance", tags=["finance"])


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    user: AuthUser = Depends(get_auth_user),
    db: Session = Depends(get_db),
):
    return FinanceService(db).get_dashboard(user.id)


@router.get("/transactions", response_model=TransactionListResponse)
async def get_transactions(
    user: AuthUser = Depends(get_auth_user),
    db: Session = Depends(get_db),
):
    return FinanceService(db).get_transactions(user.id)
