import hmac
import hashlib
from datetime import datetime, timezone, timedelta

import razorpay
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User
from app.repositories.payment_repository import PaymentRepository
from app.repositories.user_repository import UserRepository

PRO_AMOUNT = 29900  # ₹299 in paise
PRO_DURATION_DAYS = 30

razorpay_client = razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))


class SubscriptionService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repository = UserRepository(db)
        self.payment_repository = PaymentRepository(db)

    def create_order(self, user_id: str) -> dict:
        db_user = self.user_repository.get_user_by_id(user_id)

        if db_user.plan == "pro" and db_user.plan_expires_at and db_user.plan_expires_at > datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Already on pro plan")

        try:
            order = razorpay_client.order.create({
                "amount": PRO_AMOUNT,
                "currency": "INR",
                "notes": {
                    "user_id": str(db_user.id),
                    "plan": "pro",
                },
            })
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Razorpay error: {str(e)}")

        return {
            "order_id": order["id"],
            "amount": PRO_AMOUNT,
            "currency": "INR",
            "razorpay_key_id": settings.razorpay_key_id,
        }

    def verify_and_activate(self, user_id: str, razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str) -> dict:
        expected_signature = hmac.new(
            settings.razorpay_key_secret.encode(),
            f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
            hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(razorpay_signature, expected_signature):
            raise HTTPException(status_code=400, detail="Invalid payment signature")

        db_user = self.user_repository.get_user_by_id(user_id)
        self._activate_pro(db_user)
        self.payment_repository.create_payment(
            user_id=db_user.id,
            razorpay_payment_id=razorpay_payment_id,
            amount=PRO_AMOUNT,
        )
        self.db.commit()

        return {
            "status": "success",
            "plan": "pro",
            "expires_at": db_user.plan_expires_at.isoformat(),
        }

    def handle_webhook(self, body: bytes, signature: str, payload: dict) -> dict:
        expected_signature = hmac.new(
            settings.razorpay_key_secret.encode(),
            body,
            hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(signature, expected_signature):
            raise HTTPException(status_code=400, detail="Invalid webhook signature")

        event = payload.get("event")
        entity = payload.get("payload", {})

        if event == "payment.captured":
            payment_entity = entity["payment"]["entity"]
            user_id = payment_entity.get("notes", {}).get("user_id")

            if user_id:
                db_user = self.user_repository.get_user_by_id(user_id)
                if db_user:
                    self._activate_pro(db_user)
                    self.db.commit()

        return {"status": "ok"}

    def reset_to_free(self, user_id: str) -> dict:
        db_user = self.user_repository.get_user_by_id(user_id)
        db_user.plan = "free"
        db_user.plan_started_at = None
        db_user.plan_expires_at = None
        self.db.commit()

        return {"status": "success", "plan": "free"}

    def get_payment_history(self, user_id: str) -> dict:
        db_user = self.user_repository.get_user_by_id(user_id)
        payments = self.payment_repository.get_payments_by_user(db_user.id)

        return {
            "plan": db_user.plan,
            "plan_expires_at": db_user.plan_expires_at.isoformat() if db_user.plan_expires_at else None,
            "payments": [
                {
                    "id": str(p.id),
                    "amount": p.amount / 100,
                    "status": p.status,
                    "created_at": p.created_at.isoformat(),
                }
                for p in payments
            ],
        }

    def _activate_pro(self, db_user: User):
        now = datetime.now(timezone.utc)
        db_user.plan = "pro"
        db_user.plan_started_at = now
        db_user.plan_expires_at = now + timedelta(days=PRO_DURATION_DAYS)
