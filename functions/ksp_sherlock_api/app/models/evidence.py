from datetime import datetime
from typing import List
from sqlalchemy import String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
from app.models.junctions import fir_evidence

class Evidence(Base):
    __tablename__ = "evidences"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    collected_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)

    # Relationships
    firs: Mapped[List["FIR"]] = relationship(
        "FIR",
        secondary=fir_evidence,
        back_populates="evidences"
    )

    def __repr__(self) -> str:
        return f"<Evidence(id={self.id}, type='{self.type}', collected_at={self.collected_at})>"
