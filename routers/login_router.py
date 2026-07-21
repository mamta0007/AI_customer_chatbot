from fastapi import APIRouter,Depends
from schemas.login_schema import Login
from db.session import get_db
from sqlalchemy.orm import Session
from services.login_service import user_login
router=APIRouter()

@router.post("/login")
def login_api(login:Login,db:Session=Depends(get_db)):
    return user_login(login,db)