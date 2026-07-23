from models.user import User
from fastapi import HTTPException
from utils.password import verify_password
from utils.jwt import create_access_token,create_refresh_token
from models.token import Token

def user_login(login,db):
    
    user=db.query(User).filter(User.email==login.email).first()
    
    #find user
    if not user:
        raise HTTPException(status_code=404,detail="user not found")
    
    #check email is verify
    if not user.status:
        raise HTTPException(status_code=403,detail="please verify your email")
    
    #password check
    if not verify_password(login.password,user.password):
        raise HTTPException(status_code=401,detail="invalid password")
    
    #create jwt
    access_token=create_access_token({"sub":str(user.id),
                                      "role":user.role.value})
    refresh_token=create_refresh_token({"sub":str(user.id),
                                        "role":user.role.value})
    
    token=Token(
        user_id=user.id,
        token=refresh_token
    )
    
    db.add(token)
    db.commit()
    db.refresh(token)
    
    return {"access_token":access_token,
            "refresh_token":refresh_token,
            "token_type":"bearer"}