from fastapi import HTTPException

from models.faq import FAQ

from vectorstore.faq_db import (
    search_faq_vector,
    save_faq
)


def search_faq(question, db):

    results = search_faq_vector(question)

    if not results:
        return None

    doc, score = results[0]

    print("FAQ Score:", score)

    if score < 0.7:
        return None

    return {
        "answer": doc.metadata["answer"],
        "category": doc.metadata.get("category"),
        "score": score
    }



def create_faq(data, db):

    existing = db.query(FAQ).filter(
        FAQ.question == data.question
    ).first()


    if existing:
        raise HTTPException(
            status_code=400,
            detail="FAQ already exists"
        )


    faq = FAQ(
        question=data.question,
        answer=data.answer,
        category=data.category
    )


    db.add(faq)
    db.commit()
    db.refresh(faq)



    # Save vector in Qdrant

    save_faq(
        question=faq.question,
        answer=faq.answer,
        faq_id=faq.id,
        category=faq.category
    )


    return {
        "message": "FAQ created successfully",
        "id": faq.id
    }