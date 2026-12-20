from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.security import get_auth_user
from app.db.postgres import get_db
from app.schemas.auth import AuthUser
from app.schemas.subscription import (
    CreateOrderResponse,
    PaymentHistoryResponse,
    ResetPlanResponse,
    VerifyPaymentRequest,
    VerifyPaymentResponse,
    WebhookResponse,
)
from app.services.subscription_service import SubscriptionService

router = APIRouter(prefix="/subscription", tags=["subscription"])

# This endpoint creates a new subscription order for the authenticated user and returns the order details.
@router.post("/create-order", response_model=CreateOrderResponse)
async def create_order(
    user: AuthUser = Depends(get_auth_user),
    db: Session = Depends(get_db),
):
    result = SubscriptionService(db).create_order(user.id)
    return CreateOrderResponse(
        order_id=result["order_id"],
        amount=result["amount"],
        currency=result["currency"],
        razorpay_key_id=result["razorpay_key_id"],
    )

# This endpoint verifies the payment made by the user and activates their subscription plan.
@router.post("/verify-payment", response_model=VerifyPaymentResponse)
async def verify_payment(
    payload: VerifyPaymentRequest,
    user: AuthUser = Depends(get_auth_user),
    db: Session = Depends(get_db),
):
    result = SubscriptionService(db).verify_and_activate(
        user_id=user.id,
        razorpay_order_id=payload.razorpay_order_id,
        razorpay_payment_id=payload.razorpay_payment_id,
        razorpay_signature=payload.razorpay_signature,
    )
    return VerifyPaymentResponse(
        status=result["status"],
        plan=result["plan"],
        expires_at=result["expires_at"],
    )

# This endpoint handles Razorpay webhook events for subscription payments.
@router.post("/webhook", response_model=WebhookResponse)
async def razorpay_webhook(request: Request, db: Session = Depends(get_db)):
    body = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")
    payload = await request.json()

    result = SubscriptionService(db).handle_webhook(body, signature, payload)
    return WebhookResponse(status=result["status"])

# This endpoint resets the user's subscription plan to "free" and returns the updated plan information.
@router.post("/reset-to-free", response_model=ResetPlanResponse)
async def reset_to_free(
    user: AuthUser = Depends(get_auth_user),
    db: Session = Depends(get_db),
):
    result = SubscriptionService(db).reset_to_free(user.id)
    return ResetPlanResponse(status=result["status"], plan=result["plan"])


# This endpoint retrieves the payment history for the authenticated user
@router.get("/payments", response_model=PaymentHistoryResponse)
async def get_payments(
    user: AuthUser = Depends(get_auth_user),
    db: Session = Depends(get_db),
):
    result = SubscriptionService(db).get_payment_history(user.id)
    return PaymentHistoryResponse(
        plan=result["plan"],
        plan_expires_at=result["plan_expires_at"],
        payments=result["payments"],
    )
