from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from schemas.faq_schema import FAQCreate
from services.faq_service import create_faq
from utils.role import require_roles
from models.user import User

router = APIRouter()


@router.post("/faqs")
def add_faq(
    data: FAQCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    return create_faq(data, db)