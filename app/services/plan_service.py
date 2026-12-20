from fastapi import HTTPException

from app.core.plans import get_plan_limits
from app.schemas.auth import PlanLimits


class PlanService:
    def __init__(self, mongo_db):
        self.mongo_db = mongo_db

    def get_user_plan_limits(self, user_id: str, plan: str) -> PlanLimits:
        plan = plan or "free"
        plan_config = get_plan_limits(plan)

        chats_used = self.mongo_db.threads.count_documents({"user_id": user_id, "is_deleted": False})
        can_create_chat = plan_config["max_chats"] == -1 or chats_used < plan_config["max_chats"]

        return PlanLimits(
            max_chats=plan_config["max_chats"],
            max_messages_per_chat=plan_config["max_messages_per_chat"],
            chats_used=chats_used,
            can_create_chat=can_create_chat,
        )

    def check_chat_limit(self, user_id: str, plan: str):
        plan = plan or "free"
        plan_config = get_plan_limits(plan)
        max_chats = plan_config["max_chats"]

        if max_chats != -1:
            chats_used = self.mongo_db.threads.count_documents({"user_id": user_id, "is_deleted": False})
            if chats_used >= max_chats:
                raise HTTPException(
                    status_code=403,
                    detail=f"Chat limit reached. Your {plan} plan allows {max_chats} chats. Upgrade to pro for unlimited chats.",
                )

    def check_message_limit(self, thread_id: str, user_id: str, plan: str, message_count: int):
        plan = plan or "free"
        plan_config = get_plan_limits(plan)
        max_messages = plan_config["max_messages_per_chat"]

        if message_count >= max_messages:
            raise HTTPException(
                status_code=403,
                detail=f"Message limit reached. Your {plan} plan allows {max_messages} messages per chat. Upgrade to pro for more messages.",
            )
