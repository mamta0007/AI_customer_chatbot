from fastapi import HTTPException
from models.ticket import Ticket
from extra.ticketmessage import TicketMessage

def reply_ticket(
    ticket_id,
    data,
    db,
    current_user
):

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    reply = TicketMessage(
        ticket_id=ticket.id,
        sender="agent",
        message=data.message
    )

    db.add(reply)

    ticket.status = "In Progress"

    db.commit()

    db.refresh(reply)

    return reply