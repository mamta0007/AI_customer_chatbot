from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from db.session import get_db
from services.logout_service import logout
from utils.auth import get_current_user
from models.user import User
from schemas.token_schema import Token_object
router=APIRouter()
@router.post("/logout")
def logout_api(request:Token_object ,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
       return logout(request.refresh_token,db,current_user)