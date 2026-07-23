from models.user import User
from fastapi import HTTPException
from datetime import datetime,timezone

def activation(token,db):
    
    user=db.query(User).filter(User.activation_token==token).first()
    
    if not user:
        raise HTTPException(status_code=400,detail="invalid token")
    
    if user.expire_at is None or datetime.now(timezone.utc)>user.expire_at:
        raise HTTPException(status_code=400,detail="token expired")
    
    user.status=True
    user.activation_token=None
    user.expire_at=None
    
    db.commit()
    return{"message":"account activate successfully"}