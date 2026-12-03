from fastapi.responses import StreamingResponse
import os
from typing import Generator

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from google import genai
from sqlalchemy import select
from sqlalchemy.orm import Mapped, mapped_column

from db import Base, DB, engine
app = FastAPI(title="Gemini Chatbot API")

from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY missing in .env file")

client = genai.Client(api_key=api_key)

from datetime import datetime
from sqlalchemy import String, Text, DateTime, func


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(String(100), index=True)
    role: Mapped[str] = mapped_column(String(20))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now()
    )


Base.metadata.create_all(bind=engine)

class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    reply: str 


def get_chat_history(db, session_id: str):
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.id.desc())
        .limit(20)
    )

    messages = db.scalars(stmt).all()

    # Reverse so messages appear in chronological order
    messages.reverse()

    return [
        {
            "role": "user" if msg.role == "user" else "model",
            "parts": [{"text": msg.content}]
        }
        for msg in messages
    ]

def generate_reply(db, session_id: str, user_message: str):
    history = get_chat_history(db, session_id)

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=history + [
                {
                    "role": "user",
                    "parts": [{"text": user_message}]
                }
            ]
        )

        reply = response.text

        if not reply:
            raise HTTPException(
                status_code=502,
                detail="Gemini returned an empty response"
            )

        # Save user's message
        db.add(ChatMessage(
            session_id=session_id,
            role="user",
            content=user_message
        ))

        # Save Gemini's reply
        db.add(ChatMessage(
            session_id=session_id,
            role="assistant",
            content=reply
        ))

        db.commit()

        return reply

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=502, detail=str(e))
    
def stream_reply(db, session_id: str, user_message: str):
    history = get_chat_history(db, session_id)

    full_reply = ""

    try:
        response = client.models.generate_content_stream(
            model="gemini-3.5-flash-lite",
            contents=history + [
                {
                    "role": "user",
                    "parts": [{"text": user_message}]
                }
            ]
        )

        for chunk in response:
            if chunk.text:
                full_reply += chunk.text
                yield chunk.text

        db.add(ChatMessage(
            session_id=session_id,
            role="user",
            content=user_message
        ))

        db.add(ChatMessage(
            session_id=session_id,
            role="assistant",
            content=full_reply
        ))

        db.commit()

    except Exception:
        db.rollback()
        raise


@app.post("/chat", response_model=ChatResponse)
def chat(data: ChatRequest, db: DB):
    reply = generate_reply(
        db,
        data.session_id,
        data.message
    )

    return ChatResponse(
        session_id=data.session_id,
        reply=reply
    )


@app.post("/chat/stream")
def chat_stream(data: ChatRequest, db: DB):
    return StreamingResponse(
        stream_reply(db, data.session_id, data.message),
        media_type="text/plain"
    )

