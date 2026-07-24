from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from db.session import get_db
from utils.role import require_roles
from models.user import User
from extra.admin_dashobard_service import get_dashboard

router=APIRouter()

@router.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    return get_dashboard(db)