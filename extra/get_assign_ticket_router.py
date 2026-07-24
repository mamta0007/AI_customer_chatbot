from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from db.session import get_db
from utils.role import require_roles
from extra.get_assigned_ticket_service import get_assigned_ticket
from models.user import User

router=APIRouter()

@router.get("/agent/tickets/{ticket_id}")
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("agent"))
):

    ticket = get_assigned_ticket(
        ticket_id,
        db,
        current_user
    )

    return {
        "id": ticket.id,
        "issue": ticket.issue,
        "category": ticket.category,
        "priority": ticket.priority,
        "status": ticket.status,
        "customer_id": ticket.user_id,
        "created_at": ticket.created_at
    }