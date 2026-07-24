from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from utils.role import require_roles
from models.user import User
from services.ticket_service import get_my_tickets

router = APIRouter()

@router.get("/my-tickets")
def my_tickets(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("customer","admin"))
):

    tickets = get_my_tickets(db, current_user)

    return {
        "count": len(tickets),
        "tickets": [
            {
                "id": ticket.id,
                "issue": ticket.issue,
                "category": ticket.category,
                "priority": ticket.priority,
                "status": ticket.status,
                "assigned_agent": ticket.assigned_agent,
                "created_at": ticket.created_at
            }
            for ticket in tickets
        ]
    }