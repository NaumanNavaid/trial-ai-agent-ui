from fastapi import FastAPI
from pydantic import BaseModel
import asyncio
from src.art_agent.main import art_agent, Runner
from agents.exceptions import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
)

app = FastAPI()

class Message(BaseModel):
    text: str

@app.post("/api/art-agent")
async def run_agent(msg: Message):
    try:
        result = await Runner.run(art_agent, msg.text)
        return {"reply": result.final_output}

    except InputGuardrailTripwireTriggered:
        return {"error": "Input not related to art 🎨"}
    except OutputGuardrailTripwireTriggered:
        return {"error": "Sensitive content filtered ⚠️"}
    except Exception as e:
        return {"error": str(e)}

@app.get("/")
async def root():
    return {"message": "Art Mentor Agent API is running 🎨"}
