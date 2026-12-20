from clerk_backend_api import Session
from fastapi import APIRouter, Depends

from app.core.security import get_auth_user, verify_clerk_token, verify_clerk_token_v2
from app.db.postgres import get_db
from app.models.user import User
from app.schemas.auth import ClerkUser, MetaDataResponse
from app.services.auth_service import AuthService
from core_brain.db.mongo import get_mongo_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/me", response_model=MetaDataResponse)
async def get_me(clerk_user: ClerkUser = Depends(verify_clerk_token_v2), db: Session = Depends(get_db), mongo_db=Depends(get_mongo_db)):
    auth_service = AuthService(db)
    user = auth_service.get_or_create_user(clerk_user_id=clerk_user.clerk_user_id, email=clerk_user.email, username=clerk_user.username)
    limits = auth_service.get_user_plan_limits(user, mongo_db)
    return MetaDataResponse(user_id=str(user.id), email=user.email, name=user.username, plan=user.plan or "free", limits=limits)

@router.get("/all-users")
async def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return {"users": users} 