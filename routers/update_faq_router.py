from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.session import get_db
from models.user import User
from models.faq import FAQ
from schemas.faq_schema import FAQUpdate
from utils.role import require_roles

from vectorstore.faq_db import (
    client,
    COLLECTION_NAME,
    faq_store
)

from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue
)


router = APIRouter()


@router.put("/update-faq/{faq_id}")
def update_faq(
    faq_id: int,
    data: FAQUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    faq = db.query(FAQ).filter(
        FAQ.id == faq_id
    ).first()


    if not faq:
        raise HTTPException(
            status_code=404,
            detail="FAQ not found"
        )


    # Update PostgreSQL

    faq.question = data.question
    faq.answer = data.answer
    faq.category=data.category

    db.commit()
    db.refresh(faq)



    # Delete old vector from Qdrant

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=Filter(
            must=[
                FieldCondition(
                    key="faq_id",
                    match=MatchValue(
                        value=faq_id
                    )
                )
            ]
        )
    )



    # Add updated vector

    faq_store.add_texts(
        texts=[
            data.question
        ],
        metadatas=[
            {
                "faq_id": faq_id,
                "answer": data.answer
            }
        ]
    )


    return {
        "message": "FAQ updated successfully",
        "faq": {
            "id": faq.id,
            "question": faq.question,
            "answer": faq.answer
        }
    }