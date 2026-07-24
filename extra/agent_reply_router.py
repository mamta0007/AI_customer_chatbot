from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from utils.role import require_roles
from extra.reply_schema import ReplyRequest
from extra.agent_reply_service import reply_ticket

router = APIRouter()

@router.post("/agent/tickets/{ticket_id}/reply")
def reply(
    ticket_id: int,
    data: ReplyRequest,
    db: Session = Depends(get_db),
    current_user = Depends(require_roles("agent"))
):

    reply = reply_ticket(
        ticket_id,
        data,
        db,
        current_user
    )

    return {
        "message": "Reply sent successfully",
        "reply": reply.message
    }