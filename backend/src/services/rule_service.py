from sqlalchemy.orm import Session
from fastapi import HTTPException
from src.models.rule import Rule
from src.schemas.rule import RuleCreate, RuleUpdate
from src.constants.log_templates import LOG_TEMPLATES
from src.constants.messages import MESSAGES
from src.utils.logger import logger


def get_rule(db: Session, rule_id: int) -> Rule:
    rule = db.query(Rule).filter(Rule.id == rule_id).first()
    if not rule:
        logger.warning(LOG_TEMPLATES["RULE_NOT_FOUND"].format(rule_id=rule_id))
        raise HTTPException(status_code=404, detail=MESSAGES["rule_not_found"])
    return rule


def get_rules(db: Session, skip: int = 0, limit: int = 100, enabled_only: bool = False) -> list[Rule]:
    query = db.query(Rule)
    if enabled_only:
        query = query.filter(Rule.is_enabled == True)
    rules = query.order_by(Rule.id.asc()).offset(skip).limit(limit).all()
    logger.info(LOG_TEMPLATES["RULE_LIST"].format(count=len(rules), enabled_only=enabled_only))
    return rules


def get_enabled_rules_map(db: Session) -> dict:
    rules = get_rules(db, enabled_only=True)
    result = {}
    for rule in rules:
        result[rule.keyword] = {
            "clause_type": rule.clause_type,
            "risk_level": rule.risk_level,
            "suggestion": rule.suggestion
        }
    return result


def create_rule(db: Session, payload: RuleCreate) -> Rule:
    existing = db.query(Rule).filter(Rule.keyword == payload.keyword).first()
    if existing:
        logger.warning(LOG_TEMPLATES["RULE_DUPLICATE"].format(keyword=payload.keyword))
        raise HTTPException(status_code=400, detail=MESSAGES["rule_duplicate"])
    rule = Rule(
        keyword=payload.keyword,
        clause_type=payload.clause_type.value,
        risk_level=payload.risk_level.value,
        suggestion=payload.suggestion,
        is_enabled=payload.is_enabled
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    logger.info(LOG_TEMPLATES["RULE_CREATE"].format(id=rule.id, keyword=rule.keyword))
    return rule


def update_rule(db: Session, rule_id: int, payload: RuleUpdate) -> Rule:
    rule = get_rule(db, rule_id)
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(value, "value"):
            setattr(rule, key, value.value)
        else:
            setattr(rule, key, value)
    db.commit()
    db.refresh(rule)
    logger.info(LOG_TEMPLATES["RULE_UPDATE"].format(id=rule.id, keyword=rule.keyword))
    return rule


def delete_rule(db: Session, rule_id: int) -> dict:
    rule = get_rule(db, rule_id)
    keyword = rule.keyword
    db.delete(rule)
    db.commit()
    logger.info(LOG_TEMPLATES["RULE_DELETE"].format(id=rule_id, keyword=keyword))
    return {"message": MESSAGES["rule_delete_ok"], "id": rule_id}


def init_default_rules(db: Session) -> None:
    from src.constants.contract import CLAUSE_KEYWORDS, ClauseType
    from src.constants.risk import RiskLevel
    existing_count = db.query(Rule).count()
    if existing_count > 0:
        return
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
            rule = Rule(
                keyword=keyword,
                clause_type=clause_type.value,
                risk_level=default_risk_levels.get(clause_type, RiskLevel.LOW).value,
                suggestion=default_suggestions.get(clause_type, ""),
                is_enabled=True
            )
            db.add(rule)
    db.commit()
    logger.info(LOG_TEMPLATES["RULE_INIT"].format(count=db.query(Rule).count()))
