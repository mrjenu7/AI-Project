from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(MONGO_URI)
db = client["ai_assistant_os"]
chat_collection = db["chats"]
conversation_collection = db["conversations"]
