from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse
from app.infrastructure.rag_engine import RAGEngine

router = APIRouter()

rag_engine = RAGEngine()

@router.post("/chat/ask")
async def ask_mentor(message: str = Body(..., embed=True)):
    chat_engine = rag_engine.get_chat_engine()
    streaming_response = await chat_engine.astream_chat(message)
    async def generate_tokens():
        async for token in streaming_response.async_response_gen():
            yield token
    return StreamingResponse(generate_tokens(), media_type="text/event-stream")
