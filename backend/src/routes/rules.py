from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from src.config.database import get_db
from src.schemas.rule import RuleCreate, RuleUpdate, RuleOut
from src.controllers import rule_controller
from src.middlewares.auth_middleware import require_auth
from src.middlewares.rbac_middleware import require_role

router = APIRouter(prefix="/api/rules", tags=["rules"])


@router.get("", response_model=list[RuleOut])
def list_rules(
    skip: int = Query(0, ge=0, description="跳过数量"),
    limit: int = Query(100, ge=1, le=1000, description="返回数量"),
    enabled_only: bool = Query(False, description="仅返回启用的规则"),
    user: dict = Depends(require_auth),
    db: Session = Depends(get_db)
):
    require_role(user, {"admin"})
    return rule_controller.list_rules(db, skip, limit, enabled_only)


@router.get("/{rule_id}", response_model=RuleOut)
def get_rule(
    rule_id: int,
    user: dict = Depends(require_auth),
    db: Session = Depends(get_db)
):
    require_role(user, {"admin"})
    return rule_controller.get_rule(db, rule_id)


@router.post("", response_model=RuleOut)
def create_rule(
    payload: RuleCreate,
    user: dict = Depends(require_auth),
    db: Session = Depends(get_db)
):
    require_role(user, {"admin"})
    return rule_controller.create_rule(db, payload)


@router.put("/{rule_id}", response_model=RuleOut)
def update_rule(
    rule_id: int,
    payload: RuleUpdate,
    user: dict = Depends(require_auth),
    db: Session = Depends(get_db)
):
    require_role(user, {"admin"})
    return rule_controller.update_rule(db, rule_id, payload)


@router.delete("/{rule_id}")
def delete_rule(
    rule_id: int,
    user: dict = Depends(require_auth),
    db: Session = Depends(get_db)
):
    require_role(user, {"admin"})
    return rule_controller.delete_rule(db, rule_id)
