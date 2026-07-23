from fastapi import HTTPException
from models.chatsession import ChatSession


def close_chat(db, current_user):

    session = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id,
        ChatSession.status == "active"
    ).first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="No active session found"
        )

    session.status = "closed"

    db.commit()

    return {
        "message": "Chat closed successfully"
    }