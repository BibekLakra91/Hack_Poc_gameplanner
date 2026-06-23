from __future__ import annotations

import os
from typing import Any

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv() -> None:
        return None

from app.tools import (
    book_ticket_mock,
    check_ticket_options,
    create_experience_plan,
    find_events,
    suggest_hotels,
    suggest_travel,
)

load_dotenv()

try:
    from google.adk.agents import LlmAgent
    from google.adk.models.lite_llm import LiteLlm
except ImportError:  # pragma: no cover
    LlmAgent = None
    LiteLlm = None


def build_model() -> Any:
    if LlmAgent is None or LiteLlm is None:
        return None
    if not os.getenv("OPENAI_API_KEY"):
        return None
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    return LiteLlm(model=f"openai/{model_name}")


def build_agent_team() -> dict[str, Any]:
    model = build_model()
    if LlmAgent is None:
        return {"available": False, "reason": "google-adk is not installed"}
    if model is None:
        return {
            "available": True,
            "model_enabled": False,
            "agent_names": [
                "intent_agent",
                "event_agent",
                "booking_agent",
                "travel_agent",
                "hotel_agent",
                "experience_agent",
                "orchestrator_agent",
            ],
        }

    intent_agent = LlmAgent(
        name="intent_agent",
        model=model,
        description="Identifies whether the user wants a VIP, budget, family, or solo IPL final experience.",
        instruction=(
            "Identify the user's planning intent for an IPL Final experience. "
            "Extract plan style, budget sensitivity, and traveler preferences. "
            "Keep the result concise and grounded in the request."
        ),
    )

    event_agent = LlmAgent(
        name="event_agent",
        model=model,
        description="Finds the right cricket event and explains the match context.",
        instruction=(
            "Use the event lookup tool to identify the relevant IPL Final event. "
            "Summarize the best event match with venue, city, date, and highlights."
        ),
        tools=[find_events],
    )

    booking_agent = LlmAgent(
        name="booking_agent",
        model=model,
        description="Checks mock ticket inventory and creates a mock booking confirmation.",
        instruction=(
            "Use ticket tools to shortlist the best available option for the requested profile. "
            "Only create a mock booking after choosing a ticket that fits the request."
        ),
        tools=[check_ticket_options, book_ticket_mock],
    )

    travel_agent = LlmAgent(
        name="travel_agent",
        model=model,
        description="Suggests practical intercity travel options for the event trip.",
        instruction=(
            "Recommend the best travel option balancing comfort, timing, and budget. "
            "Prefer clean, direct recommendations."
        ),
        tools=[suggest_travel],
    )

    hotel_agent = LlmAgent(
        name="hotel_agent",
        model=model,
        description="Suggests hotel stays near the stadium aligned to budget and plan profile.",
        instruction=(
            "Use hotel data to recommend a stay that fits the user's budget, travel party, and experience profile."
        ),
        tools=[suggest_hotels],
    )

    experience_agent = LlmAgent(
        name="experience_agent",
        model=model,
        description="Builds the final match-day experience plan and itinerary.",
        instruction=(
            "Use the structured trip inputs to produce a clean, premium itinerary. "
            "Focus on practical sequencing, expected costs, and the requested plan style."
        ),
        tools=[create_experience_plan],
    )

    orchestrator_agent = LlmAgent(
        name="orchestrator_agent",
        model=model,
        description="Coordinates the IPL Final planning flow across specialist agents.",
        instruction=(
            "You coordinate an IPL Final experience planning workflow. "
            "Delegate to intent_agent first, then event_agent, booking_agent, travel_agent, hotel_agent, "
            "and experience_agent. Build a final answer with a clear itinerary, ticket choice, travel plan, "
            "hotel recommendation, and mock confirmation details."
        ),
        sub_agents=[
            intent_agent,
            event_agent,
            booking_agent,
            travel_agent,
            hotel_agent,
            experience_agent,
        ],
    )

    return {
        "available": True,
        "model_enabled": True,
        "intent_agent": intent_agent,
        "event_agent": event_agent,
        "booking_agent": booking_agent,
        "travel_agent": travel_agent,
        "hotel_agent": hotel_agent,
        "experience_agent": experience_agent,
        "orchestrator_agent": orchestrator_agent,
    }
