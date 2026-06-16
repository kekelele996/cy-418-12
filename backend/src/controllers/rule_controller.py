from sqlalchemy.orm import Session
from src.services import rule_service
from src.schemas.rule import RuleCreate, RuleUpdate
from src.utils.logger import logger


def list_rules(db: Session, skip: int = 0, limit: int = 100, enabled_only: bool = False):
    try:
        return rule_service.get_rules(db, skip, limit, enabled_only)
    except Exception as exc:
        msg = f"Rule list failed: {exc}"
        logger.error(msg)
        raise


def get_rule(db: Session, rule_id: int):
    try:
        return rule_service.get_rule(db, rule_id)
    except Exception as exc:
        msg = f"Rule[id={rule_id}] get failed: {exc}"
        logger.error(msg)
        raise


def create_rule(db: Session, payload: RuleCreate):
    try:
        return rule_service.create_rule(db, payload)
    except Exception as exc:
        msg = f"Rule[keyword={payload.keyword}] create failed: {exc}"
        logger.error(msg)
        raise


def update_rule(db: Session, rule_id: int, payload: RuleUpdate):
    try:
        return rule_service.update_rule(db, rule_id, payload)
    except Exception as exc:
        msg = f"Rule[id={rule_id}] update failed: {exc}"
        logger.error(msg)
        raise


def delete_rule(db: Session, rule_id: int):
    try:
        return rule_service.delete_rule(db, rule_id)
    except Exception as exc:
        msg = f"Rule[id={rule_id}] delete failed: {exc}"
        logger.error(msg)
        raise
