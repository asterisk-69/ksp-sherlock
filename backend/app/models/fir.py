from datetime import date, time, datetime
from typing import List, Optional
from sqlalchemy import String, Text, Date, Time, Float, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base
from app.models.junctions import fir_victims, fir_suspects, fir_evidence

class FIR(Base):
    __tablename__ = "firs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    fir_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    incident_date: Mapped[date] = mapped_column(Date, nullable=False)
    incident_time: Mapped[time] = mapped_column(Time, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # Under Investigation, Chargesheeted, etc.
    
    district_id: Mapped[int] = mapped_column(ForeignKey("districts.id", ondelete="RESTRICT"), nullable=False)
    station_id: Mapped[int] = mapped_column(ForeignKey("police_stations.id", ondelete="RESTRICT"), nullable=False)
    officer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("officers.id", ondelete="SET NULL"), nullable=True)
    crime_type_id: Mapped[int] = mapped_column(ForeignKey("crime_types.id", ondelete="RESTRICT"), nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    # Relationships
    district: Mapped["District"] = relationship("District", back_populates="firs")
    station: Mapped["PoliceStation"] = relationship("PoliceStation", back_populates="firs")
    officer: Mapped[Optional["Officer"]] = relationship("Officer", back_populates="firs")
    crime_type: Mapped["CrimeType"] = relationship("CrimeType", back_populates="firs")
    
    victims: Mapped[List["Victim"]] = relationship(
        "Victim",
        secondary=fir_victims,
        back_populates="firs"
    )
    suspects: Mapped[List["Suspect"]] = relationship(
        "Suspect",
        secondary=fir_suspects,
        back_populates="firs"
    )
    evidences: Mapped[List["Evidence"]] = relationship(
        "Evidence",
        secondary=fir_evidence,
        back_populates="firs"
    )

    def __repr__(self) -> str:
        return f"<FIR(id={self.id}, number='{self.fir_number}', status='{self.status}')>"
