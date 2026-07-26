from typing import List, Optional
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class Officer(Base):
    __tablename__ = "officers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    badge_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    rank: Mapped[str] = mapped_column(String(50), nullable=False)
    station_id: Mapped[Optional[int]] = mapped_column(ForeignKey("police_stations.id", ondelete="SET NULL"), nullable=True)

    # Relationships
    station: Mapped[Optional["PoliceStation"]] = relationship("PoliceStation", back_populates="officers")
    firs: Mapped[List["FIR"]] = relationship("FIR", back_populates="officer")

    def __repr__(self) -> str:
        return f"<Officer(id={self.id}, badge='{self.badge_number}', name='{self.full_name}')>"
