from typing import List
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class CrimeType(Base):
    __tablename__ = "crime_types"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Relationships
    firs: Mapped[List["FIR"]] = relationship("FIR", back_populates="crime_type")

    def __repr__(self) -> str:
        return f"<CrimeType(id={self.id}, name='{self.name}', category='{self.category}')>"
