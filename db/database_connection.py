from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
load_dotenv()

BASE_URL=os.getenv("BASE_URL")

engine=create_engine(BASE_URL)
session_local=sessionmaker(bind=engine)


Base=declarative_base()   