from fastapi import APIRouter,Depends
from db.session import get_db
from sqlalchemy.orm import Session
from services.activation_service import activation


router=APIRouter()

@router.get("/activate")
def activate_account(token:str,db:Session=Depends(get_db)):
    return activation(token,db)

