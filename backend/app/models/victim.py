from typing import List, Optional
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
from app.models.junctions import fir_victims

class Victim(Base):
    __tablename__ = "victims"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    gender: Mapped[str] = mapped_column(String(20), nullable=False)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Relationships
    firs: Mapped[List["FIR"]] = relationship(
        "FIR",
        secondary=fir_victims,
        back_populates="victims"
    )

    def __repr__(self) -> str:
        return f"<Victim(id={self.id}, name='{self.name}', gender='{self.gender}', age={self.age})>"
