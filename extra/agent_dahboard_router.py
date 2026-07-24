from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from models.user import User
from utils.role import require_roles
from extra.agent_dashboard_service import get_agent_dashboard

router = APIRouter()

@router.get("/agent/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("agent","admin"))
):

    return get_agent_dashboard(
        db,
        current_user
    )