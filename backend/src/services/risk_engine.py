from sqlalchemy.orm import Session
from src.constants.risk import RiskLevel
from src.constants.contract import ClauseType
from src.constants.log_templates import LOG_TEMPLATES
from src.utils.logger import logger
from src.services.rule_service import get_enabled_rules_map


def scan_text(text: str, db: Session | None = None) -> list[dict]:
    risks: list[dict] = []
    rules_map = get_enabled_rules_map(db) if db else _get_fallback_rules()
    for keyword, rule_info in rules_map.items():
        pos = text.find(keyword)
        if pos >= 0:
            clause_type = ClauseType(rule_info["clause_type"])
            risk_level = RiskLevel(rule_info["risk_level"])
            suggestion = rule_info.get("suggestion", "建议补充责任边界、期限和举证要求。")
            logger.info(LOG_TEMPLATES["RISK_ITEM_CREATE"].format(
                clause_type=clause_type.value, risk_level=risk_level.value
            ))
            risks.append({
                "id": len(risks) + 1,
                "clause_type": clause_type,
                "risk_level": risk_level,
                "description": f"命中关键词 {keyword}",
                "suggestion": suggestion,
                "start_pos": pos,
                "end_pos": pos + len(keyword)
            })
    return risks or [{
        "id": 1,
        "clause_type": ClauseType.OTHER,
        "risk_level": RiskLevel.NONE,
        "description": "未发现明显风险",
        "suggestion": "保持人工复核。",
        "start_pos": 0,
        "end_pos": 0
    }]


def _get_fallback_rules() -> dict:
    from src.constants.contract import CLAUSE_KEYWORDS
    from src.constants.risk import RiskLevel
    fallback = {}
    default_suggestions = {
        ClauseType.BREACH: "建议明确违约责任边界、赔偿限额和举证责任。",
        ClauseType.IP: "建议明确知识产权归属、使用范围和侵权责任。",
        ClauseType.CONFIDENTIALITY: "建议明确保密范围、期限和保密义务例外。",
        ClauseType.DISPUTE: "建议明确争议解决方式、管辖法院和适用法律。",
        ClauseType.PAYMENT: "建议明确付款时间、金额、逾期责任和发票要求。",
        ClauseType.OTHER: "建议根据实际情况进行人工复核。"
    }
    default_risk_levels = {
        ClauseType.BREACH: RiskLevel.HIGH,
        ClauseType.PAYMENT: RiskLevel.HIGH,
        ClauseType.IP: RiskLevel.MEDIUM,
        ClauseType.CONFIDENTIALITY: RiskLevel.MEDIUM,
        ClauseType.DISPUTE: RiskLevel.MEDIUM,
        ClauseType.OTHER: RiskLevel.LOW
    }
    for clause_type, keywords in CLAUSE_KEYWORDS.items():
        for keyword in keywords:
            fallback[keyword] = {
                "clause_type": clause_type.value,
                "risk_level": default_risk_levels.get(clause_type, RiskLevel.LOW).value,
                "suggestion": default_suggestions.get(clause_type, "")
            }
    return fallback
