from fastapi import APIRouter,Depends
from db.session import get_db
from sqlalchemy.orm import Session
from schemas.register_schema import Register
from services.register_service import register_user
router=APIRouter()

@router.post("/register")
def register_api(register_data:Register,db:Session=Depends(get_db)):
    return register_user(register_data,db)