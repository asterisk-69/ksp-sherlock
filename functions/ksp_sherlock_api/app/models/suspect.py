from typing import List, Optional
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
from app.models.junctions import fir_suspects

class Suspect(Base):
    __tablename__ = "suspects"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    gender: Mapped[str] = mapped_column(String(20), nullable=False)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # Global status: Absconding, Arrested, etc.

    # Relationships
    firs: Mapped[List["FIR"]] = relationship(
        "FIR",
        secondary=fir_suspects,
        back_populates="suspects"
    )

    def __repr__(self) -> str:
        return f"<Suspect(id={self.id}, name='{self.name}', status='{self.status}')>"
