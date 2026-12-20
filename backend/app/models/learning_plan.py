"""Saved LearningPlan ORM model tracking learner progress along suggested paths."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import DateTime, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class LearningPlan(Base):
    """Persisted learning-path plan generated for a learner and target role."""

    __tablename__ = "learning_plans"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid4())
    )
    learner_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    role_profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("role_profiles.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    steps: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    completed_skill_ids: Mapped[list[str]] = mapped_column(
        JSON, nullable=False, default=list
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
