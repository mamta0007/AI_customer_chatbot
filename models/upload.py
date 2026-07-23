from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from db.database_connection import Base

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True)

    file_name = Column(String(255), nullable=False)

    file_type = Column(String(50), nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )