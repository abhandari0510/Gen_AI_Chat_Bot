import json
import logging

import openlit

from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from ollama import AsyncClient


# --------------------------------------------------
# Logging
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("genai-observability")


# --------------------------------------------------
# OpenLIT initialization
# --------------------------------------------------

openlit.init(
    application_name="Ollama_AI_Assistant",
    environment="Production",
    otlp_endpoint="http://127.0.0.1:4318",
    capture_message_content=True
)


# --------------------------------------------------
# OpenTelemetry tracer
# --------------------------------------------------

tracer = trace.get_tracer("ollama-ai-assistant")


# --------------------------------------------------
# FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="GenAI Observability Lab",
    description="A locally hosted GenAI application powered by Ollama",
    version="0.2.0"
)


# --------------------------------------------------
# CORS configuration
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://13.201.0.27:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# Ollama client
# --------------------------------------------------

ollama_client = AsyncClient(
    host="http://localhost:11434"
)


# --------------------------------------------------
# Pydantic models
# --------------------------------------------------

class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    model: str = "qwen2.5:3b"
    conversation_id: str


# --------------------------------------------------
# Helper: Convert messages to GenAI format
# --------------------------------------------------

def format_genai_messages(messages):

    formatted_messages = []

    for message in messages:

        formatted_messages.append({
            "role": message.role,
            "parts": [
                {
                    "type": "text",
                    "content": message.content
                }
            ]
        })

    return json.dumps(formatted_messages)


# --------------------------------------------------
# Root endpoint
# --------------------------------------------------

@app.get("/")
async def root():

    return {
        "application": "GenAI Observability Lab",
        "status": "running",
        "version": "0.2.0"
    }


# --------------------------------------------------
# Health endpoint
# --------------------------------------------------

@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }


# --------------------------------------------------
# Chat endpoint
# --------------------------------------------------

@app.post("/api/chat")
async def chat(request: ChatRequest):

    async def generate():

        stream = None

        complete_response = []
        final_chunk = None

        generation_completed = False
        finish_reason = "error"

        # --------------------------------------------------
        # Start dedicated Agent Observability generation span
        # --------------------------------------------------

        span_name = f"chat {request.model}"

        with tracer.start_as_current_span(span_name) as span:

            try:

                # ------------------------------------------
                # Generation identity and metadata
                # ------------------------------------------

                span.set_attribute(
                    "agento11y.record",
                    True
                )

                span.set_attribute(
                    "gen_ai.operation.name",
                    "chat"
                )

                span.set_attribute(
                    "gen_ai.provider.name",
                    "ollama"
                )

                span.set_attribute(
                    "gen_ai.request.model",
                    request.model
                )

                span.set_attribute(
                    "gen_ai.conversation.id",
                    request.conversation_id
                )

                span.set_attribute(
                    "gen_ai.agent.name",
                    "ollama-assistant"
                )

                span.set_attribute(
                    "gen_ai.input.messages",
                    format_genai_messages(request.messages)
                )

                span.set_attribute(
                    "gen_ai.output.type",
                    "text"
                )

                # ------------------------------------------
                # Log generation start
                # ------------------------------------------

                logger.info(
                    "Starting generation | conversation_id=%s | "
                    "model=%s | trace_id=%s",

                    request.conversation_id,
                    request.model,

                    format(
                        span.get_span_context().trace_id,
                        "032x"
                    )
                )

                # ------------------------------------------
                # Ollama streaming inference
                # ------------------------------------------

                stream = await ollama_client.chat(
                    model=request.model,

                    messages=[
                        message.model_dump()
                        for message in request.messages
                    ],

                    stream=True
                )

                # ------------------------------------------
                # Process streaming response
                # ------------------------------------------

                async for chunk in stream:

                    final_chunk = chunk

                    token = chunk.message.content

                    if token:

                        complete_response.append(token)

                        yield json.dumps({
                            "type": "token",
                            "content": token
                        }) + "\n"

                    if chunk.done:

                        generation_completed = True

                        finish_reason = (
                            getattr(chunk, "done_reason", None)
                            or "stop"
                        )

                        yield json.dumps({
                            "type": "done",
                            "done": True
                        }) + "\n"

                # ------------------------------------------
                # Assemble complete response
                # ------------------------------------------

                final_response = "".join(complete_response)

                # ------------------------------------------
                # Capture output messages
                # ------------------------------------------

                output_message = [{
                    "role": "assistant",
                    "parts": [
                        {
                            "type": "text",
                            "content": final_response
                        }
                    ],
                    "finish_reason": finish_reason
                }]

                span.set_attribute(
                    "gen_ai.output.messages",
                    json.dumps(output_message)
                )

                # ------------------------------------------
                # Capture token usage
                # ------------------------------------------

                if final_chunk is not None:

                    input_tokens = getattr(
                        final_chunk,
                        "prompt_eval_count",
                        None
                    )

                    output_tokens = getattr(
                        final_chunk,
                        "eval_count",
                        None
                    )

                    if input_tokens is not None:

                        span.set_attribute(
                            "gen_ai.usage.input_tokens",
                            int(input_tokens)
                        )

                    if output_tokens is not None:

                        span.set_attribute(
                            "gen_ai.usage.output_tokens",
                            int(output_tokens)
                        )

                    response_model = getattr(
                        final_chunk,
                        "model",
                        None
                    )

                    if response_model:

                        span.set_attribute(
                            "gen_ai.response.model",
                            response_model
                        )

                # ------------------------------------------
                # Record generation status
                # ------------------------------------------

                if generation_completed:

                    span.set_attribute(
                        "gen_ai.response.finish_reasons",
                        [finish_reason]
                    )

                    logger.info(
                        "Generation completed | conversation_id=%s | "
                        "response_length=%s | finish_reason=%s",

                        request.conversation_id,
                        len(final_response),
                        finish_reason
                    )

                else:

                    span.set_attribute(
                        "gen_ai.response.finish_reasons",
                        ["error"]
                    )

                    logger.warning(
                        "Generation ended without completion | "
                        "conversation_id=%s",

                        request.conversation_id
                    )

            except GeneratorExit:

                # Client disconnected while streaming.
                span.set_attribute(
                    "gen_ai.output.messages",
                    format_genai_messages([
                        ChatMessage(
                            role="assistant",
                            content="".join(complete_response)
                        )
                    ])
                )

                span.set_attribute(
                    "gen_ai.response.finish_reasons",
                    ["error"]
                )

                logger.warning(
                    "Client disconnected | conversation_id=%s",
                    request.conversation_id
                )

                raise

            except Exception as e:

                logger.exception(
                    "Generation failed | conversation_id=%s",

                    request.conversation_id
                )

                span.record_exception(e)

                span.set_status(
                    Status(
                        StatusCode.ERROR,
                        str(e)
                    )
                )

                span.set_attribute(
                    "gen_ai.output.messages",
                    format_genai_messages([
                        ChatMessage(
                            role="assistant",
                            content="".join(complete_response)
                        )
                    ])
                )

                span.set_attribute(
                    "gen_ai.response.finish_reasons",
                    ["error"]
                )

                yield json.dumps({
                    "type": "error",
                    "content": str(e)
                }) + "\n"

            finally:

                # ------------------------------------------
                # Close Ollama stream
                # ------------------------------------------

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
