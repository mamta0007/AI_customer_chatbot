from models.user import User, UserRole
from fastapi import HTTPException
from utils.password import hash_password
import secrets
from datetime import datetime, timedelta
from services.send_activation_link_service import send_activation_link
from .resend_activation_email_service import resend_activation_link
def create_agent_service(agent_data, db):

    existing_user = db.query(User).filter(
        User.email == agent_data.email
    ).first()

    if existing_user and existing_user.status:
        raise HTTPException(409,"email already exists and is active")
        
    if existing_user and not existing_user.status:
        existing_user.name=agent_data.name
        existing_user.password=hash_password(agent_data.password)
        return resend_activation_link(existing_user,db
                                      )

    hashed_password = hash_password(agent_data.password)

    activation_token = secrets.token_urlsafe(32)
    expire_at = datetime.utcnow() + timedelta(minutes=5)

    agent = User(
        name=agent_data.name,
        email=agent_data.email,
        password=hashed_password,
        role=UserRole.AGENT,      # ⭐ Difference
        status=False,
        activation_token=activation_token,
        expire_at=expire_at
    )

    try:
        db.add(agent)
        db.commit()
        db.refresh(agent)

        return send_activation_link(
            agent.email,
            agent.activation_token
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create agent."
        )