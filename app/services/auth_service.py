from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import PlanLimits
from app.services.plan_service import PlanService


class AuthService:
    def __init__(self, db: Session):
       self.user_repository = UserRepository(db)

    def get_or_create_user(self, clerk_user_id: str, email: str = "", username: str = "") -> User:
        user = self.user_repository.get_user(clerk_user_id)
        if not user:
            user = self.user_repository.create_user(clerk_user_id, email, username)
        return user

    def get_user_plan_limits(self, user: User, mongo_db) -> PlanLimits:
        plan_service = PlanService(mongo_db)
        return plan_service.get_user_plan_limits(str(user.id), user.plan)
