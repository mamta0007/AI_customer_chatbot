from db.database_connection import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, func
import enum


class UserRole(str, enum.Enum):
    CUSTOMER = "customer"
    AGENT = "agent"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)

    status = Column(Boolean, default=False)

    activation_token = Column(String, nullable=True)
    expire_at = Column(DateTime(timezone=True), nullable=True)

    reset_token = Column(String, nullable=True)
    reset_token_expire_at = Column(DateTime(timezone=True), nullable=True)

    role = Column(
        Enum(UserRole),
        default=UserRole.CUSTOMER,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )