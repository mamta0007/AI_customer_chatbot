# routers/admin_faq.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.session import get_db
from models.faq import FAQ
from models.user import User
from utils.role import require_roles

router = APIRouter()


@router.get("/show-faq")
def get_faq(
    category:str | None = None,
    db:Session = Depends(get_db),
    current_user:User=Depends(require_roles("admin"))
):

    query = db.query(FAQ)

    if category:
        query = query.filter(
            FAQ.category == category
        )

    return query.all()