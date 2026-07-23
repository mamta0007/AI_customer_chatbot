from fastapi import HTTPException,Request,Depends
from models.user import User
from sqlalchemy.orm import Session
from db.session import get_db
from utils.jwt import verify_token

def get_current_user(request:Request,db:Session=Depends(get_db)):
    try:
        token=request.headers.get("Authorization")
        
        if not token:
            raise HTTPException(status_code=401,detail="token not found")
        
        token=token.split(" ")[1]
        payload=verify_token(token)
        user_id=payload.get("sub")
        
        user=db.query(User).filter(User.id == int(user_id)).first()
        
        if not user:
            raise HTTPException (status_code=401,detail="user not found")
        
        return user
    
    

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )