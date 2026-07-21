from models.token import Token
from fastapi import HTTPException

def logout(refresh_token,db,current_user):
    token=db.query(Token).filter(Token.token==refresh_token,
                                 Token.user_id==current_user.id
                                 ).first()
    if not token:
        raise HTTPException(status_code=404,detail="refresh token not found")
    
    
    db.delete(token)
    db.commit()
    
    return{"message":"logged out successfully"}
    