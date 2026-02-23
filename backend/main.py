from fastapi import FastAPI
from routes.chat import router as chat_router
from routes.conversation import router as conversation_router
app = FastAPI()

app.include_router(chat_router)
app.include_router(conversation_router)
@app.get("/")
def root():
    return {"message": "AI Assistant OS Running"}