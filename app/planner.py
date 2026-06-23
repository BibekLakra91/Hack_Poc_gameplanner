from __future__ import annotations

from typing import Any

from app.agents import build_agent_team
from app.tools import (
    book_ticket_mock,
    check_ticket_options,
    create_experience_plan,
    find_events,
    suggest_hotels,
    suggest_travel,
)


def _infer_travelers(profile: str) -> int:
    profile_lower = profile.lower()
    if profile_lower == "family":
        return 3
    return 1


def _map_profile_to_tier(profile: str, tier: str) -> str:
    if profile.lower() == "vip":
        return "VIP"
    if profile.lower() == "budget":
        return "Budget"
    return tier


def run_demo_orchestration(
    request: str,
    budget_inr: int,
    source_city: str,
    experience_profile: str,
    experience_tier: str,
    customer_name: str = "Demo User",
) -> dict[str, Any]:
    travelers = _infer_travelers(experience_profile)
    normalized_tier = _map_profile_to_tier(experience_profile, experience_tier)

    events_result = find_events(request)
    event = events_result["events"][0]

    tickets_result = check_ticket_options(
        event_id=event["event_id"],
        budget_inr=budget_inr,
        travelers=travelers,
        experience_profile=experience_profile,
    )
    ticket = tickets_result["recommended_options"][0]

    booking = book_ticket_mock(
        event_id=event["event_id"],
        ticket_id=ticket["ticket_id"],
        travelers=travelers,
        customer_name=customer_name,
    )

    travel = suggest_travel(
        source_city=source_city,
        destination_city=event["city"],
        budget_inr=budget_inr,
        experience_tier=normalized_tier,
    )

    hotel = suggest_hotels(
        city=event["city"],
        budget_inr=max(budget_inr - ticket["total_cost_inr"], 0),
        nights=1,
        experience_profile=experience_profile,
        travelers=travelers,
    )

    final_plan = create_experience_plan(
        user_request=request,
        experience_profile=experience_profile,
        experience_tier=normalized_tier,
        event=event,
        ticket=ticket,
        booking=booking,
        travel=travel,
        hotel=hotel["recommended_option"],
        budget_inr=budget_inr,
        travelers=travelers,
    )

    return {
        "agents": build_agent_team(),
        "intent": {
            "request_type": "IPL Final planning",
            "profile": experience_profile,
            "tier": normalized_tier,
            "travelers": travelers,
        },
        "event_result": events_result,
        "ticket_result": tickets_result,
        "booking_result": booking,
        "travel_result": travel,
        "hotel_result": hotel,
        "final_plan": final_plan,
    }


def format_final_plan(result: dict[str, Any]) -> str:
    plan = result["final_plan"]
    event = plan["event"]
    ticket = plan["ticket"]
    travel = plan["travel"]
    hotel = plan["hotel"]

    hotel_line = (
        f"{hotel['name']} ({hotel['area']}) at INR {hotel['nightly_rate_inr']:,}/night"
        if hotel
        else "No hotel selected"
    )

    extras = "\n".join(f"- {item}" for item in plan["extras"])
    itinerary = "\n".join(f"{idx}. {item}" for idx, item in enumerate(plan["itinerary"], start=1))

    sections = [
        f"{plan['profile']} IPL Final Plan",
        "",
        "Match",
        f"- {event['name']} at {event['venue']}, {event['city']}",
        f"- Date: {event['date']}",
        "",
        "Ticket",
        f"- {ticket['category']}",
        f"- Total ticket cost: INR {ticket['total_cost_inr']:,}",
        f"- Mock confirmation ID: {plan['booking']['confirmation_id']}",
        "",
        "Travel",
        f"- {travel['mode']} from {result['travel_result']['source_city']} to {travel['destination_city']}",
        f"- Duration: {travel['duration']}",
        f"- Estimated cost per traveler: INR {travel['estimated_cost_inr']:,}",
        "",
        "Hotel",
        f"- {hotel_line}",
        "",
        "Budget",
        f"- Planned spend: INR {plan['estimated_total_inr']:,}",
        f"- Budget: INR {plan['budget_inr']:,}",
        f"- Buffer left: INR {plan['budget_buffer_inr']:,}",
        "",
        "Match-Day Itinerary",
        itinerary,
        "",
        "Experience Extras",
        extras if extras else "- None",
    ]
    return "\n".join(sections).strip()
