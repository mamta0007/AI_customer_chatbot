from fastapi import HTTPException
from models.user import User
from datetime import datetime,timezone
from utils.password import hash_password,verify_password

def new_password(token,password,db):
    user=db.query(User).filter(User.reset_token==token).first()
    
    if not user:
        raise HTTPException(status_code=401,detail="invalid token")
    
    if user.reset_token_expire_at is None or datetime.now(timezone.utc) > user.reset_token_expire_at:
        raise HTTPException(status_code=401, detail="token is expired")
    
    #new password should not be same as old
    if verify_password(password,user.password):
        raise HTTPException(status_code=401,detail="new password cannot be same as old")
    
    new_hashed_password=hash_password(password) 
    user.password=new_hashed_password
    user.reset_token=None
    user.reset_token_expire_at=None
    
    db.commit()
    return {"message":"password reset successfully"}
        
    
    
    
    