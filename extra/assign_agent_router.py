from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from models.user import User
from extra.agent_schema import AssignAgent
from extra.assign_agent_service import assign_agent
from utils.role import require_roles

router = APIRouter()

@router.patch("/tickets/{ticket_id}/assign")
def assign_ticket(
    ticket_id: int,
    data: AssignAgent,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    ticket = assign_agent(
        ticket_id,
        data,
        db
    )

    return {
        "message": "Agent assigned successfully",
        "ticket_id": ticket.id,
        "assigned_agent": ticket.assigned_agent,
        "status": ticket.status
    }