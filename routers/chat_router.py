from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.session import get_db
from schemas.chat_schema import ChatRequest
from services.chat_service import chat
from models.user import User
from utils.role import require_roles

router = APIRouter()

@router.post("/chat")
def chat_api(
    data: ChatRequest,
    db: Session = Depends(get_db),
    current_user:User=Depends(require_roles("customer", "admin"))
):
    return chat(data.question, db,current_user)