from services.gemini_service import ask_ai
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database.db import chat_collection

router = APIRouter()

class ChatRequest(BaseModel):
    message: str


@router.post("/")
def chatbot(request: ChatRequest):

    try:

        ai_response = ask_ai(request.message)

        chat_collection.insert_one(
            {
                "user_message": request.message,
                "bot_response": ai_response
            }
        )

        return {
            "status": "success",
            "user_message": request.message,
            "bot_response": ai_response
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    