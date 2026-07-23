from fastapi import APIRouter,Depends,File,UploadFile
from models.user import User
from utils.role import require_roles
from db.session import get_db
from sqlalchemy.orm import Session
from services.upload_service import upload

router=APIRouter()

@router.post("/admin-upload")
def upload_api(file:UploadFile=File(...),db:Session=Depends(get_db),
               current_user:User=Depends(require_roles("admin"))):
    return upload(file,db,current_user)
