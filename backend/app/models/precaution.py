"""OceanWatch — Precaution Model (SQLite-compatible)"""

from typing import Optional
from sqlalchemy import Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDMixin


class Precaution(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "precautions"
    __table_args__ = (Index("ix_precautions_hazard_type", "hazard_type"),)

    hazard_type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    safety_guidelines: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evacuation_advice: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    dos: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    donts: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    emergency_contacts: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    multilingual_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON
    icon: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    def __repr__(self) -> str:
        return f"<Precaution {self.title}>"
