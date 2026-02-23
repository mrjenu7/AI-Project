from fastapi import APIRouter
from pydantic import BaseModel
from services.llm_service import generate_response

router = APIRouter()

class ChatRequest(BaseModel):
    username: str
    conversation_id: str
    message: str

@router.post("/chat")
async def chat(request: ChatRequest):
    reply = await generate_response(request.username, request.conversation_id, request.message)
    return {"reply": reply}
