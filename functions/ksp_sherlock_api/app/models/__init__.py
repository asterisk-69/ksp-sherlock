from app.models.base import Base
from app.models.district import District
from app.models.police_station import PoliceStation
from app.models.officer import Officer
from app.models.crime_type import CrimeType
from app.models.fir import FIR
from app.models.victim import Victim
from app.models.suspect import Suspect
from app.models.evidence import Evidence
from app.models.junctions import fir_victims, fir_suspects, fir_evidence

__all__ = [
    "Base",
    "District",
    "PoliceStation",
    "Officer",
    "CrimeType",
    "FIR",
    "Victim",
    "Suspect",
    "Evidence",
    "fir_victims",
    "fir_suspects",
    "fir_evidence"
]
