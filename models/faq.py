from sqlalchemy import Column, Integer, String, Text,DateTime,func
from db.database_connection import Base

class FAQ(Base):
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True)

    question = Column(String, nullable=False)

    answer = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    category = Column(
        String,
        nullable=False,
        default="General"
    )