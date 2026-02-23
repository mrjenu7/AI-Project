from fastapi import APIRouter
from pydantic import BaseModel
from database.mongo import conversation_collection, chat_collection
import uuid
from datetime import datetime

router = APIRouter()

class CreateConversationRequest(BaseModel):
    username: str
    title: str = "New Chat"

@router.post("/conversation/create")
async def create_conversation(request: CreateConversationRequest):
    conversation_id = str(uuid.uuid4())

    conversation_collection.insert_one({
        "conversation_id": conversation_id,
        "username": request.username,
        "title": request.title,
        "created_at": datetime.utcnow()
    })

    return {
        "conversation_id": conversation_id,
        "title": request.title
    }

@router.get("/conversation/list/{username}")
async def list_conversation(username: str):
    conversations = list(conversation_collection.find(
        {"username": username},
        {"_id": 0}
    ))
    return conversations

@router.get("/usage/{username}")
async def get_user_usage(username: str):
    messages = chat_collection.find(
        {"username": username, "role": "assistant"}
    )

    total_tokens = 0

    for msg in messages:
        total_tokens += msg.get("total_tokens", 0)
    
    return {
        "username": username,
        "total tokens used": total_tokens
    }

@router.get("/conversation/history/{conversation_id}")
async def conversation_history(conversation_id: str):
    messages = list(chat_collection.find(
        {"conversation_id": conversation_id},
        {"_id": 0}
    ).sort("_id", 1))

    return messages