from typing import List
from sqlalchemy import String, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

class PoliceStation(Base):
    __tablename__ = "police_stations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id", ondelete="CASCADE"), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    # Relationships
    district: Mapped["District"] = relationship("District", back_populates="police_stations")
    officers: Mapped[List["Officer"]] = relationship(
        "Officer",
        back_populates="station"
    )
    firs: Mapped[List["FIR"]] = relationship(
        "FIR",
        back_populates="station"
    )

    def __repr__(self) -> str:
        return f"<PoliceStation(id={self.id}, name='{self.name}', district_id={self.district_id})>"
