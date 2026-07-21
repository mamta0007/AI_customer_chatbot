from fastapi import APIRouter,Depends
from db.session import get_db
from schemas.new_password_schema import New_password
from sqlalchemy.orm import Session
from services.new_password_service import new_password
router=APIRouter()
@router.post("/reset-password")
def reset_password_api(token:str,request:New_password,db:Session=Depends(get_db)):
    return new_password(token,request.password,db)