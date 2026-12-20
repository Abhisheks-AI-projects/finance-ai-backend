import uuid
from datetime import datetime

from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.db.postgres import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    clerk_user_id: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=True
    )

    username: Mapped[str] = mapped_column(
        String(255),
        nullable=True
    )

    plan: Mapped[str] = mapped_column(
        String(20),
        default="free",
        nullable=False
    )

    razorpay_customer_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    razorpay_subscription_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    plan_started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    plan_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )