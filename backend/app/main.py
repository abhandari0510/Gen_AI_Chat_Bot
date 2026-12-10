
import json

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from ollama import AsyncClient

app = FastAPI(
    title="GenAI Observability Lab",
    description="A locally hosted GenAI application powered by Ollama",
    version="0.2.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ollama client
ollama_client = AsyncClient(host="http://localhost:11434")


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    model: str = "qwen2.5:3b"


@app.get("/")
async def root():
    return {
        "application": "GenAI Observability Lab",
        "status": "running",
        "version": "0.2.0"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/api/chat")
async def chat(request: ChatRequest):

    async def generate():

        stream = None

        try:
            stream = await ollama_client.chat(
                model=request.model,
                messages=[
                    message.model_dump()
                    for message in request.messages
                ],
                stream=True
            )

            async for chunk in stream:

                token = chunk.message.content

                if token:
                    yield json.dumps({
                        "type": "token",
                        "content": token
                    }) + "\n"

                if chunk.done:
                    yield json.dumps({
                        "type": "done",
                        "done": True
                    }) + "\n"

        except Exception as e:
            yield json.dumps({
                "type": "error",
                "content": str(e)
            }) + "\n"

        finally:
            if stream is not None:
                await stream.aclose()

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
