from fastapi import APIRouter,Depends
from services.chat_closed_service import close_chat
from sqlalchemy.orm import Session
from db.session import get_db
from models.user import User
from utils.role import require_roles

router=APIRouter()

@router.put("/chat-closed")
def chat_closed_api( db:Session=Depends(get_db), 
                    current_user:User=Depends(require_roles("admin","customer"))):
    return close_chat( db, current_user)