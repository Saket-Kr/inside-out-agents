from pydantic import BaseModel


class StartRequest(BaseModel):
    situation: str


class MessageRequest(BaseModel):
    session_id: str
    message: str
