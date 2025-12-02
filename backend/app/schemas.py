from pydantic import BaseModel

class NLRequest(BaseModel):
    user: str
    prompt: str
    execute: bool = False
