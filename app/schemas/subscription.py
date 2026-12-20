from pydantic import BaseModel


class VerifyPaymentRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class CreateOrderResponse(BaseModel):
    order_id: str
    amount: int
    currency: str
    razorpay_key_id: str


class VerifyPaymentResponse(BaseModel):
    status: str
    plan: str
    expires_at: str


class WebhookResponse(BaseModel):
    status: str


class ResetPlanResponse(BaseModel):
    status: str
    plan: str


class PaymentItem(BaseModel):
    id: str
    amount: float
    status: str
    created_at: str


class PaymentHistoryResponse(BaseModel):
    plan: str
    plan_expires_at: str | None
    payments: list[PaymentItem]
