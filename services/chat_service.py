from vectorstore.qdrant_db import search
from .groq_service import generate_answer
from .language_detection_service import detect_language
from models.ticket import Ticket
from .translation_service import (
    translate_to_english,
    translate_from_english
)
from services.faq_service import search_faq

from models.message import Message
from models.chatsession import ChatSession
from services.ticket_analysis_service import analyze_ticket


def chat(question, db, current_user):
    
    top_score = None
    
    ticket_id = None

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

   
    # Search FAQ
    faq = search_faq(english_question, db)

    if faq:

        answer = faq["answer"]
        source = "FAQ"
        

    else:

        source = "RAG"

        # Search Vector DB
        results = search(english_question)
        if not results:
            top_score = 0
        else:
            top_doc, top_score = results[0]
                
        

        if top_score < 0.50:
            
            analysis = analyze_ticket(english_question)

            ticket = Ticket(
                user_id=current_user.id,
                issue=question,
                status="Open",
                category = analysis["category"],
                priority = analysis["priority"],
                sentiment = analysis["sentiment"])
                

            db.add(ticket)
            db.commit()
            db.refresh(ticket)
            
            ticket_id = ticket.id

            answer = (
    f"Sorry, I couldn't find a confident answer.\n"
    f"A support ticket has been created.\n"
    f"Ticket ID: {ticket.id}"
)

            source = "Ticket"
        
        else:
            context = "\n".join(
                doc.page_content
                for doc, score in results
            )

            answer = generate_answer(
                english_question,
                context
            )

            source = "RAG"
    print("RAG Score:", top_score)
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
    "answer": answer,
    "score": top_score,
    "ticket_id": ticket_id
}