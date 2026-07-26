from sqlalchemy import Table, Column, ForeignKey, Integer, DateTime, func
from app.models.base import Base

# Junction table for FIR and Victim (M:N)
fir_victims = Table(
    "fir_victims",
    Base.metadata,
    Column("fir_id", Integer, ForeignKey("firs.id", ondelete="CASCADE"), primary_key=True),
    Column("victim_id", Integer, ForeignKey("victims.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime, server_default=func.now(), nullable=False)
)

# Junction table for FIR and Suspect (M:N)
fir_suspects = Table(
    "fir_suspects",
    Base.metadata,
    Column("fir_id", Integer, ForeignKey("firs.id", ondelete="CASCADE"), primary_key=True),
    Column("suspect_id", Integer, ForeignKey("suspects.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime, server_default=func.now(), nullable=False)
)

# Junction table for FIR and Evidence (M:N)
fir_evidence = Table(
    "fir_evidence",
    Base.metadata,
    Column("fir_id", Integer, ForeignKey("firs.id", ondelete="CASCADE"), primary_key=True),
    Column("evidence_id", Integer, ForeignKey("evidences.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime, server_default=func.now(), nullable=False)
)
