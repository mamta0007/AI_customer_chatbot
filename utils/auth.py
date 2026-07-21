from fastapi import HTTPException,Request,Depends
from models.user import User
from sqlalchemy.orm import Session
from db.session import get_db
from jose import jwt,JWTError
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM="HS256"

def get_current_user(request:Request,db:Session=Depends(get_db)):
    try:
        token=request.headers.get("Authorization")
        
        if not token:
            raise HTTPException(status_code=401,detail="token not found")
        
        token=token.split(" ")[1]
        data=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        user_id=data.get("sub")
        
        user=db.query(User).filter(user_id==User.id).first()
        
        if not user:
            raise HTTPException (status_code=401,detail="user not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401,detail="invalid token")
