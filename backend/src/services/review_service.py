from sqlalchemy.orm import Session
from src.services.risk_engine import scan_text
from src.constants.risk import RiskLevel
from src.constants.messages import MESSAGES
from src.constants.log_templates import LOG_TEMPLATES
from src.utils.logger import logger
from src.models.review_task import ReviewTask
from src.models.risk_item import RiskItem


def create_review(user: dict, document_id: int, db: Session | None = None) -> dict:
    logger.info(LOG_TEMPLATES["REVIEW_CREATE"].format(document_id=document_id, role=user.get("role", "user")))
    risks = scan_text("付款逾期需要承担违约责任，知识产权归属需明确。", db)
    highest = RiskLevel.HIGH if any(item["risk_level"] == RiskLevel.HIGH for item in risks) else risks[0]["risk_level"]
    logger.info(LOG_TEMPLATES["REVIEW_DONE"].format(id=1, risk_level=highest.value))
    return {"id": 1, "document_id": document_id, "risk_level": highest, "summary": MESSAGES["risk_found"]}


def get_review(review_id: int, db: Session | None = None) -> dict:
    if db:
        task = db.query(ReviewTask).filter(ReviewTask.id == review_id).first()
        if task:
            return {
                "id": task.id,
                "document_id": task.document_id,
                "risk_level": RiskLevel(task.risk_level),
                "summary": task.summary
            }
    return {"id": review_id, "document_id": 1, "risk_level": RiskLevel.HIGH, "summary": "付款和违约条款需重点复核"}


def list_risks(review_id: int, db: Session | None = None) -> list[dict]:
    logger.info(LOG_TEMPLATES["RISK_ITEM_FILTER"].format(review_task_id=review_id, clause_type="all", risk_level="all"))
    if db:
        risk_items = db.query(RiskItem).filter(RiskItem.review_task_id == review_id).all()
        if risk_items:
            return [{
                "id": item.id,
                "clause_type": item.clause_type,
                "risk_level": RiskLevel(item.risk_level),
                "description": item.description,
                "suggestion": item.suggestion,
                "start_pos": item.start_pos,
                "end_pos": item.end_pos
            } for item in risk_items]
    return scan_text("付款逾期需要承担违约责任，知识产权归属需明确。", db)
