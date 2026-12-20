"""RoleProfile and RoleSkillRequirement ORM models for employer benchmarks."""

from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class RoleProfile(Base):
    """Employer-defined target competency profile for a job role."""

    __tablename__ = "role_profiles"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid4())
    )
    slug: Mapped[str] = mapped_column(
        String(80), unique=True, index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    department: Mapped[str] = mapped_column(String(80), nullable=False)
    seniority: Mapped[str] = mapped_column(String(40), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_by: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    requirements: Mapped[list["RoleSkillRequirement"]] = relationship(
        back_populates="role_profile",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class RoleSkillRequirement(Base):
    """Weighted skill target belonging to a RoleProfile."""

    __tablename__ = "role_skill_requirements"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid4())
    )
    role_profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("role_profiles.id", ondelete="CASCADE"), index=True
    )
    skill_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("skills.id", ondelete="CASCADE"), index=True
    )
    required_level: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    weight: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    role_profile: Mapped[RoleProfile] = relationship(back_populates="requirements")
