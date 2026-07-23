from fastapi import Depends, HTTPException
from models.user import User
from utils.auth import get_current_user

def require_roles(*roles):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role.value not in roles:
            raise HTTPException(
          
                status_code=403,
                detail="Permission denied"
            )
        return current_user

    return role_checker