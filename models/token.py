from db.database_connection import Base
from sqlalchemy import Column,String,Integer,ForeignKey

class Token(Base):
    __tablename__="refresh_token"
    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("users.id"),index=True)
    
    token=Column(String,unique=True)
    