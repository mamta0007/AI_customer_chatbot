from sqlalchemy import Column, Integer, ForeignKey, Text, DateTime, String
from sqlalchemy.sql import func
from db.database_connection import Base

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("chat_sessions.id")
    )

    sender = Column(String)

    message = Column(Text)
    source = Column(String(20))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
 