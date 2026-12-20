from pydantic import BaseModel


class ClerkUser(BaseModel):
    clerk_user_id: str
    email: str
    username: str


class AuthUser(BaseModel):
    id: str
    email: str | None = None
    username: str | None = None
    plan: str = "free"


class PlanLimits(BaseModel):
    max_chats: int
    max_messages_per_chat: int
    chats_used: int
    can_create_chat: bool


class MetaDataResponse(BaseModel):
    user_id: str
    email: str | None = None
    name: str | None = None
    plan: str = "free"
    limits: PlanLimits | None = None
