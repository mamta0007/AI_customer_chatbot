from models.token import Token
from fastapi import HTTPException 
from utils.jwt import verify_token,jwt,create_access_token,create_refresh_token
from models.user import User
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM="HS256"
def refresh_token(token,db):
    
    db_token=db.query(Token).filter(Token.token==token).first()
    
    if not token:
        raise HTTPException(status_code=401,detail="invalid token")
    
    #verify token
    payload=jwt.decode(db_token.token,SECRET_KEY,algorithms=[ALGORITHM])
    
    user_id=payload.get("sub")
     
    if not user_id:
        raise HTTPException(status_code=401,detail="invalid token")
    
    user=db.query(User).filter(int(user_id)==User.id).first()
    
    if not user:
        raise HTTPException (status_code=404 , detail="user not found")
    
    db.delete(db_token)
    
    new_access_token=create_access_token({"sub":user.id})
    
    new_refresh_token=create_refresh_token({"sub":user.id})
    
    token=Token(token=new_refresh_token,user_id=user.id)
    
    db.add(token)
    db.commit()
    db.refresh(token)
    
    return {"access_token":new_access_token,
            "refresh_token":new_refresh_token,
            "token_type":"bearer"}
    