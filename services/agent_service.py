from models.user import User, UserRole
from fastapi import HTTPException
from utils.password import hash_password

def create_agent_service(agent_data, db):

    existing_user = db.query(User).filter(
        User.email == agent_data.email
    ).first()

    if existing_user:
        raise HTTPException(409,"user already exists ")


    hashed_password = hash_password(agent_data.password)
    
    agent = User(
        name=agent_data.name,
        email=agent_data.email,
        password=hashed_password,
        role=UserRole.AGENT,      # ⭐ Difference
        status=True,
       
    )

    try:
        db.add(agent)
        db.commit()
        db.refresh(agent)

        return {"message":"agent created"}
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create agent."
        )