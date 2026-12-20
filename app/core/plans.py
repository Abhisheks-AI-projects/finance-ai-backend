PLAN_LIMITS = {
    "free": {
        "max_chats": 5,
        "max_messages_per_chat": 5,
    },
    "pro": {
        "max_chats": -1,  # unlimited
        "max_messages_per_chat": 10,
    },
}


def get_plan_limits(plan: str) -> dict:
    return PLAN_LIMITS.get(plan, PLAN_LIMITS["free"])
