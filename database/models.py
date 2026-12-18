"""SQLAlchemy ORM models for CyberGRC."""
from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey, Text,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    """Application user with a role-based access level."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(32), nullable=False, default="Auditor")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class Control(Base):
    """ISO 27001:2022 Annex A control entry (Statement of Applicability)."""
    __tablename__ = "controls"

    id = Column(Integer, primary_key=True)
    control_id = Column(String(16), unique=True, nullable=False, index=True)
    theme = Column(String(32), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, default="")
    soc2_mapping = Column(String(128), default="")
    applicable = Column(String(8), default="Yes")           # Yes / No
    justification = Column(Text, default="")
    status = Column(String(32), default="Not Started")
    effectiveness = Column(Float, default=0.0)             # 0.0 – 1.0
    owner = Column(String(128), default="")
    evidence_note = Column(Text, default="")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    risks = relationship("Risk", back_populates="control")


class Risk(Base):
    """Inherent vs. residual risk entry in the risk register."""
    __tablename__ = "risks"

    id = Column(Integer, primary_key=True)
    asset_name = Column(String(255), nullable=False)
    threat = Column(Text, default="")
    vulnerability = Column(Text, default="")
    linked_control_id = Column(Integer, ForeignKey("controls.id"), nullable=True)

    inherent_likelihood = Column(Integer, default=3)
    inherent_impact = Column(Integer, default=3)
    inherent_score = Column(Integer, default=9)

    residual_likelihood = Column(Integer, default=3)
    residual_impact = Column(Integer, default=3)
    residual_score = Column(Integer, default=9)

    treatment = Column(String(32), default="Mitigate")
    status = Column(String(32), default="Open")
    owner = Column(String(128), default="")
    sla_due_date = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    control = relationship("Control", back_populates="risks")


class AuditLog(Base):
    """Append-only change history entry. Never edited or deleted from the UI."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    username = Column(String(64), default="system")
    entity_type = Column(String(32), default="")
    entity_id = Column(Integer, nullable=True)
    field_changed = Column(String(64), default="")
    old_value = Column(Text, default="")
    new_value = Column(Text, default="")
