from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from schemas.forgot_password_schema import Email
from db.session import get_db
from services.forgot_password_service import forgot_password

router=APIRouter()

@router.post("/forgot-password")
def forgot_password_api(email:Email,db:Session=Depends(get_db)):
    return forgot_password(email.email,db)
