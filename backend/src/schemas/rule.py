from pydantic import BaseModel, Field
from src.constants.risk import RiskLevel
from src.constants.contract import ClauseType
from datetime import datetime


class RuleBase(BaseModel):
    keyword: str = Field(..., max_length=128, description="关键词")
    clause_type: ClauseType = Field(default=ClauseType.OTHER, description="条款类型")
    risk_level: RiskLevel = Field(default=RiskLevel.LOW, description="风险等级")
    suggestion: str = Field(default="", description="建议文案")
    is_enabled: bool = Field(default=True, description="是否启用")


class RuleCreate(RuleBase):
    pass


class RuleUpdate(BaseModel):
    keyword: str | None = Field(None, max_length=128, description="关键词")
    clause_type: ClauseType | None = Field(None, description="条款类型")
    risk_level: RiskLevel | None = Field(None, description="风险等级")
    suggestion: str | None = Field(None, description="建议文案")
    is_enabled: bool | None = Field(None, description="是否启用")


class RuleOut(RuleBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
