from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from db.session import get_db
from models.user import User
from utils.role import require_roles
from models.faq import FAQ
from vectorstore.faq_db import client,COLLECTION_NAME
from qdrant_client.models import Filter, FieldCondition, MatchValue


router=APIRouter()

@router.delete("/delete-faq/{faq_id}")
def delete_faq_api(
    faq_id:int,
    db:Session = Depends(get_db),
    current_user:User=Depends(require_roles("admin"))
):
    faq = db.query(FAQ).filter(
        FAQ.id == faq_id
    ).first()


    if not faq:
        raise HTTPException(
            status_code=404,
            detail="FAQ not found"
        )


    # Delete PostgreSQL
    try:
        client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="metadata.faq_id",
                        match=MatchValue(value=faq_id)
                    )
                ]
            )
        )
        
        db.delete(faq)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to delete FAQ"
        )

    return {
        "message":"FAQ deleted successfully"
    }