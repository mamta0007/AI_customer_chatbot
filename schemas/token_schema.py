from pydantic import BaseModel

class Token_object(BaseModel):
    refresh_token:str