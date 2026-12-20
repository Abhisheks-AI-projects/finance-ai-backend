from sqlalchemy.orm import Session

from app.models.payment import Payment


class PaymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_payment(self, user_id, razorpay_payment_id: str, amount: int, status: str = "captured") -> Payment:
        payment = Payment(
            user_id=user_id,
            razorpay_payment_id=razorpay_payment_id,
            razorpay_subscription_id=None,
            amount=amount,
            status=status,
        )
        self.db.add(payment)
        return payment

    def get_payments_by_user(self, user_id) -> list[Payment]:
        return (
            self.db.query(Payment)
            .filter(Payment.user_id == user_id)
            .order_by(Payment.created_at.desc())
            .all()
        )
