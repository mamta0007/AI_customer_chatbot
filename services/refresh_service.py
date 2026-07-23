from models.token import Token
from fastapi import HTTPException 
from utils.jwt import verify_token,create_access_token,create_refresh_token
from models.user import User
from dotenv import load_dotenv
import os

load_dotenv()


def refresh_token(token,db):
    
    db_token=db.query(Token).filter(Token.token==token).first()
    
    if not db_token:
        raise HTTPException(status_code=401,detail="invalid token")
    
    #verify token
    try:
        payload=verify_token(db_token.token)
        user_id=payload.get("sub")
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="token is expire or invalid"
        )
    
    
     
    if not user_id:
        raise HTTPException(status_code=401,detail="invalid token")
    
    user=db.query(User).filter(int(user_id)==User.id).first()
    
    if not user:
        raise HTTPException (status_code=404 , detail="user not found")
    
    db.delete(db_token)
    
    new_access_token=create_access_token({"sub":str(user.id),
                                          "role":user.role.value})
    
    new_refresh_token=create_refresh_token({"sub":str(user.id),
                                            "role":user.role.value})
    
    token=Token(token=new_refresh_token,user_id=user.id)
    
    db.add(token)
    db.commit()
    
    
    return {"access_token":new_access_token,
            "refresh_token":new_refresh_token,
            "token_type":"bearer"}
    