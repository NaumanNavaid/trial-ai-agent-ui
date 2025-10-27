from typing import Any
from openai import AsyncOpenAI
from agents import (
    Agent,
    GuardrailFunctionOutput,
    RunContextWrapper,
    Runner,
    OpenAIChatCompletionsModel,
    TResponseInputItem,
    input_guardrail,
    output_guardrail,
    set_tracing_disabled
)
from agents.exceptions import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
)
from dotenv import find_dotenv, load_dotenv
from pydantic import BaseModel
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
# 🎨 INPUT GUARDRAIL
# ==========================================================
class ArtCheck(BaseModel):
    is_art_related: bool
    reason: str

@input_guardrail
async def check_art_input(
    ctx: RunContextWrapper[Any],
    agent: Agent[Any],
    input_data: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:
    input_agent = Agent(
        "ArtInputGuardrail",
        instructions=(
            "Check if the input is related to art, painting, drawing, color theory, techniques, composition, "
            "art history, or creativity. "
            "Respond ONLY in JSON format: { is_art_related: true/false, reason: '...' }."
        ),
        model=model,
        output_type=ArtCheck,
    )

    result = await Runner.run(input_agent, input_data, context=ctx.context,)
    output: ArtCheck = result.final_output

    if not output.is_art_related:
        return GuardrailFunctionOutput(
            output_info=output.reason,
            tripwire_triggered=True,
        )

    return GuardrailFunctionOutput(
        output_info=output.reason,
        tripwire_triggered=False,
    )

# ==========================================================
# 🚫 OUTPUT GUARDRAIL
# ==========================================================
FORBIDDEN_TOPICS = {
    "violence",
    "weapon",
    "blood",
    "politics",
    "war",
    "sex",
    "religion",
    "drugs",
}

@output_guardrail(name="safe_art_output")
async def safe_art_output_guardrail(
    ctx: RunContextWrapper[Any],
    agent: Agent[Any],
    output: str,
) -> GuardrailFunctionOutput:
    txt = output.lower() if output else ""

    if any(word in txt for word in FORBIDDEN_TOPICS):
        return GuardrailFunctionOutput(
            output_info="Let's keep our art talk peaceful and creative 🎨✨",
            tripwire_triggered=True,
        )

    return GuardrailFunctionOutput(
        output_info=output,
        tripwire_triggered=False,
    )

# ==========================================================
# 🧠 MAIN AGENT
# ==========================================================
art_agent = Agent(
    "ArtMentorAgent",
    instructions=(
        "You are a warm, creative art mentor who helps with painting, color theory, techniques, "
        "composition, and creativity. "
        "Give encouraging and constructive feedback. Avoid sensitive or unrelated topics."
    ),
    model=model,
    input_guardrails=[check_art_input],
    output_guardrails=[safe_art_output_guardrail],
)

# ==========================================================
# 🚀 INTERACTIVE MODE
# ==========================================================
async def main():
    print("\n🎨 Welcome to the Art Mentor Agent!")
    print("Type your question about art (or 'exit' to quit).")
    print("--------------------------------------------------")

    while True:
        user_input = input("\n🎤 You: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("👋 Goodbye, keep creating beautiful art!")
            break

        try:
            result = await Runner.run(art_agent, user_input, )
            print(f"🎨 ArtMentor: {result.final_output}")

        except InputGuardrailTripwireTriggered:
            print("🚫 Blocked: Input not related to art.")
        except OutputGuardrailTripwireTriggered:
            print("⚠️ Blocked: Sensitive content filtered.")

# ==========================================================
# 🏁 RUN
# ==========================================================
if __name__ == "__main__":
    asyncio.run(main())



