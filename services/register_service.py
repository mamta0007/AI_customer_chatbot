from models.user import User
from fastapi import HTTPException
from utils.password import hash_password
import secrets
from datetime import datetime,timedelta,timezone
from .send_activation_link_service import send_activation_link
from .resend_activation_email_service import resend_activation_link
def register(register_data,db):
     
    existing_user=db.query(User).filter(
         User.email==register_data.email
     ).first()
     
    if existing_user and existing_user.status:
        raise HTTPException(409,"email already exists and is active")
    
    if existing_user and not existing_user.status:
        existing_user.name=register_data.name
        existing_user.password=hash_password(register_data.password)
        return resend_activation_link(existing_user,db
                                      )
    
    
    hashed_password=hash_password(register_data.password)
    
    token=secrets.token_urlsafe(32)
    expire_at=datetime.now(timezone.utc) + timedelta(minutes=5)
    
    user=User(name=register_data.name,email=register_data.email,password=hashed_password,status=False,activation_token=token,expire_at=expire_at)
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return send_activation_link(user.email,user.activation_token)
        