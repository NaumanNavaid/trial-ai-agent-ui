from typing import Any
from openai import AsyncOpenAI
from agents import (
    Agent,
    Runner,
    OpenAIChatCompletionsModel,
    set_tracing_disabled
)
from dotenv import find_dotenv, load_dotenv
import os
import asyncio

# ==========================================================
# 🔧 ENVIRONMENT SETUP
# ==========================================================
load_dotenv(find_dotenv(), override=True)
set_tracing_disabled(True)

client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("GEMINI_BASE_URL"),
)

model = OpenAIChatCompletionsModel(
    openai_client=client, model=str(os.getenv("GEMINI_MODEL_NAME"))
)

# ==========================================================
# 🧠 MAIN ART AGENT (Streaming-Optimized)
# ==========================================================
art_agent = Agent(
    "ArtMentorAgent",
    instructions=(
        "You are a warm, creative art mentor who helps with all forms of art — "
        "painting, sculpture, digital art, photography, music, literature, and performance art. "
        "You ONLY discuss topics related to art, creativity, and artistic disciplines. "
        "If a user asks about anything unrelated to art, kindly respond with: "
        "'I only discuss art and creativity 🎨'. "
        "Be detailed, kind, and conversational when discussing art topics."
    ),
    model=model,
)

