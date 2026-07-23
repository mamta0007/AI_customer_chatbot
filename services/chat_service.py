from vectorstore.qdrant_db import search
from .groq_service import generate_answer
from .language_detection_service import detect_language
from .translation_service import (
    translate_to_english,
    translate_from_english
)
from services.faq_service import search_faq

from models.message import Message
from models.chatsession import ChatSession


def chat(question, db, current_user):

    # Detect customer language
    language = detect_language(question)

    # Translate to English if needed
    if language != "en":
        english_question = translate_to_english(question)
    else:
        english_question = question

    # Get active chat session
    session = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id,
        ChatSession.status == "active"
    ).first()

    # Create session if not exists
    if not session:
        session = ChatSession(
            user_id=current_user.id
        )
        db.add(session)
        db.commit()
        db.refresh(session)

    # Save customer message
    db.add(
        Message(
            session_id=session.id,
            sender="customer",
            message=question
        )
    )
    db.commit()

    # Default source
    source = "FAQ"

    # Search FAQ
    faq = search_faq(english_question, db)

    if faq:

        answer = faq["answer"]

    else:

        source = "RAG"

        # Search Vector DB
        results = search(english_question)

        context = "\n".join(
            doc.page_content
            for doc, score in results
        )

        # Generate answer using LLM
        answer = generate_answer(
            english_question,
            context
        )

    # Translate answer back to customer's language
    if language != "en":
        answer = translate_from_english(
            answer,
            language
        )

    # Save AI response
    db.add(
        Message(
            session_id=session.id,
            sender="ai",
            message=answer,
            source=source
        )
    )

    db.commit()

    return {
        "session_id": session.id,
        "language": language,
        "source": source,
        "answer": answer
    }