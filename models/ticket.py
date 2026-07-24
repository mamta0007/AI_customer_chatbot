from sqlalchemy import Column, Integer,String,ForeignKey,Text,DateTime
from db.database_connection import Base
from datetime import datetime

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    issue = Column(Text, nullable=False)

    priority = Column(String, default="Medium")

    status = Column(String, default="Open")

    category = Column(String)
    
    sentiment = Column(String)

    assigned_agent = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )