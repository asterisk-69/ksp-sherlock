from typing import List
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class District(Base):
    __tablename__ = "districts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)

    # Relationships
    police_stations: Mapped[List["PoliceStation"]] = relationship(
        "PoliceStation",
        back_populates="district",
        cascade="all, delete-orphan"
    )
    firs: Mapped[List["FIR"]] = relationship(
        "FIR",
        back_populates="district"
    )

    def __repr__(self) -> str:
        return f"<District(id={self.id}, name='{self.name}')>"
