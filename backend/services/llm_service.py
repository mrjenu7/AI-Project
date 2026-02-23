from unittest import result
from database.mongo import conversation_collection
from database.mongo import chat_collection
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.getenv("OPENROUTER_API_KEY")

async def generate_response(username, conversation_id, message):

    conversation = conversation_collection.find_one(
        {"conversation_id": conversation_id}
    )

    if conversation and conversation["title"] == "New Chat":
        neW_title = await generate_title(message)

        conversation_collection.update_one(
            {"conversation_id": conversation_id},
            {"$set": {"title": neW_title}}
        )
     #store user message:
    chat_collection.insert_one({
        "username": username,
        "conversation_id": conversation_id,
        "role": "user",
        "content": message
    })

    #fetch last messages:
    history = list(chat_collection.find({
        "username": username,
        "conversation_id": conversation_id
    }).sort("_id", -1).limit(10))

    history.reverse()

    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant."
        }
    ]
    
    for msg in history:
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })


    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "openai/gpt-4o-mini",
        "messages": messages
    }

    response = requests.post(API_URL, headers=headers, json=data)

    if response.status_code != 200:
        print("API Error:", response.text)
        return "Error: AI Service unavailable."
    
    result = response.json()

    #safe extraction:
    choices = result.get("choices", [])
    if not choices:
        print("Invalid responses:", result)
        return "Error: Invalid AI Response."
    
    assistant_reply = choices[0]["message"]["content"]
    usage = result.get("usage", {})
    prompt_tokens = usage.get("prompt_tokens", 0)
    completion_tokens = usage.get("completion_tokens", 0)
    total_tokens = usage.get("total_tokens", 0)

    #store assistant reply:
    chat_collection.insert_one({
        "username": username,
        "conversation_id": conversation_id,
        "role": "assistant",
        "content": assistant_reply,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens
    })
    
    return assistant_reply





    
async def generate_title(message):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "openai/gpt-4o-mini",
        "messages": [
            {
                "role": "system",
                "content": "Genarate a short 4-6 word conversation title."
            },
            {
                "role": "user",
                "content": message
            }
        ],
        "max_tokens": 20
    }

    response = requests.post(API_URL, headers=headers, json=data)

    if response.status_code != 200:
        return "New Chat"
    
    result = response.json()
    return result["choices"][0]["message"]["content"].strip()