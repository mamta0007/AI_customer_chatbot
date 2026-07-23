from fastapi import APIRouter,Depends
from models.user import User
from schemas.register_schema import Register
from sqlalchemy.orm import Session
from db.session import get_db
from utils.role import require_roles
from services.agent_service import create_agent_service
router=APIRouter()

@router.post("/admin/create-agent")
def create_agent(
    agent: Register,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    return create_agent_service(agent, db)