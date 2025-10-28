from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from openai.types.responses import ResponseTextDeltaEvent
from src.art_agent.main import art_agent, Runner
from agents.exceptions import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
)
import asyncio

app = FastAPI()


class Message(BaseModel):
    text: str


@app.post("/api/art-agent")
async def run_agent(msg: Message):
    try:
        # Streamed run
        result = Runner.run_streamed(art_agent, msg.text)

        async def generate_stream():
            try:
                async for event in result.stream_events():
                    if (
                        event.type == "raw_response_event"
                        and isinstance(event.data, ResponseTextDeltaEvent)
                    ):
                        if event.data.delta:
                            yield event.data.delta
            except InputGuardrailTripwireTriggered:
                yield "\n⚠️ Input not related to art 🎨"
            except OutputGuardrailTripwireTriggered:
                yield "\n⚠️ Sensitive content filtered ⚠️"
            except Exception as stream_err:
                print(f"Error during stream generation: {stream_err}")
                yield f"\n[Stream Error: {stream_err}]"

        return StreamingResponse(generate_stream(), media_type="text/plain")

    except Exception as e:
        # Only catch unexpected setup-level errors (not stream ones)
        return {"error": str(e)}


@app.get("/")
async def root():
    return {"message": "Art Mentor Agent API is running 🎨"}
