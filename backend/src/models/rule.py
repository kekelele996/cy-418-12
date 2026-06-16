from sqlalchemy import String, Integer, DateTime, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from src.config.database import Base
from src.constants.contract import ClauseType
from src.constants.risk import RiskLevel


class Rule(Base):
    __tablename__ = "rules"
    id: Mapped[int] = mapped_column(primary_key=True)
    keyword: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    clause_type: Mapped[str] = mapped_column(String(32), default=ClauseType.OTHER.value)
    risk_level: Mapped[str] = mapped_column(String(32), default=RiskLevel.LOW.value)
    suggestion: Mapped[str] = mapped_column(Text, default="")
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
