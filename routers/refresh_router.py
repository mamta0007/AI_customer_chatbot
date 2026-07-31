from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from db.session import get_db
from services.refresh_service import refresh_token
from schemas.token_schema import Token_object

router=APIRouter()

@router.post("/refresh")
def referesh_api(request:Token_object,db:Session=Depends(get_db)):
    return refresh_token(request.refresh_token,db)
    