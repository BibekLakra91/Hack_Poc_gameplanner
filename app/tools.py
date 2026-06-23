from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any
import random

from app.data import EVENTS_DB, HOTELS_DB, TICKETS_DB, TRAVEL_DB


def _match_profile_preference(experience_profile: str) -> dict[str, Any]:
    profile = experience_profile.lower()
    if profile == "vip":
        return {"min_ticket_price": 30000, "hotel_styles": {"Luxury", "Premium"}}
    if profile == "family":
        return {"max_ticket_price": 18000, "hotel_styles": {"Premium", "Standard"}}
    if profile == "solo fan":
        return {"max_ticket_price": 20000, "hotel_styles": {"Standard", "Budget", "Premium"}}
    return {"max_ticket_price": 12000, "hotel_styles": {"Budget", "Standard"}}


def find_events(query: str, sport: str = "Cricket") -> dict[str, Any]:
    """Find relevant events for the user's request."""
    query_lower = query.lower()
    matches = [
        event
        for event in EVENTS_DB
        if sport.lower() == event["sport"].lower()
        and ("ipl" in query_lower or "final" in query_lower or event["name"].lower() in query_lower)
    ]
    return {"query": query, "events": deepcopy(matches or EVENTS_DB)}


def check_ticket_options(
    event_id: str,
    budget_inr: int,
    travelers: int,
    experience_profile: str,
) -> dict[str, Any]:
    """Return mock ticket inventory and shortlist options."""
    profile_rules = _match_profile_preference(experience_profile)
    tickets = [ticket for ticket in TICKETS_DB if ticket["event_id"] == event_id]

    viable = []
    for ticket in tickets:
        total_cost = ticket["price_inr"] * travelers
        within_budget = total_cost <= budget_inr
        inventory_ok = ticket["inventory"] >= travelers
        profile_fit = True
        if "min_ticket_price" in profile_rules:
            profile_fit = ticket["price_inr"] >= profile_rules["min_ticket_price"]
        if "max_ticket_price" in profile_rules:
            profile_fit = ticket["price_inr"] <= profile_rules["max_ticket_price"]
        viable.append(
            {
                **deepcopy(ticket),
                "total_cost_inr": total_cost,
                "within_budget": within_budget,
                "inventory_ok": inventory_ok,
                "profile_fit": profile_fit,
                "recommended": within_budget and inventory_ok and profile_fit,
            }
        )

    recommended = [ticket for ticket in viable if ticket["recommended"]]
    if not recommended:
        recommended = sorted(
            viable,
            key=lambda item: (
                not item["inventory_ok"],
                abs(item["total_cost_inr"] - budget_inr),
                item["price_inr"],
            ),
        )[:2]

    return {
        "event_id": event_id,
        "travelers": travelers,
        "budget_inr": budget_inr,
        "ticket_inventory": viable,
        "recommended_options": recommended,
    }


def book_ticket_mock(
    event_id: str,
    ticket_id: str,
    travelers: int,
    customer_name: str,
) -> dict[str, Any]:
    """Simulate a booking response with confirmation details."""
    seed = f"{event_id}:{ticket_id}:{travelers}:{customer_name}"
    random.seed(seed)
    confirmation = f"MOCK-IPL-{random.randint(100000, 999999)}"
    return {
        "status": "confirmed",
        "event_id": event_id,
        "ticket_id": ticket_id,
        "travelers": travelers,
        "customer_name": customer_name,
        "confirmation_id": confirmation,
        "booked_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "notes": "This is a mock booking confirmation for demo purposes.",
    }


def suggest_travel(
    source_city: str,
    destination_city: str,
    budget_inr: int,
    experience_tier: str,
) -> dict[str, Any]:
    """Suggest mock intercity travel options."""
    routes = [
        deepcopy(route)
        for route in TRAVEL_DB
        if route["source_city"].lower() == source_city.lower()
        and route["destination_city"].lower() == destination_city.lower()
    ]
    if not routes:
        routes = [
            {
                "route_id": "fallback_flight_01",
                "source_city": source_city,
                "destination_city": destination_city,
                "mode": "Flight",
                "duration": "2h 15m",
                "estimated_cost_inr": 7600,
                "comfort": "High",
            }
        ]

    tier_order = {"vip": ["Flight"], "standard": ["Flight", "Train"], "budget": ["Train", "Cab", "Flight"]}
    preferred_modes = tier_order.get(experience_tier.lower(), ["Flight", "Train", "Cab"])
    routes.sort(key=lambda item: (preferred_modes.index(item["mode"]) if item["mode"] in preferred_modes else 99, item["estimated_cost_inr"]))

    return {
        "source_city": source_city,
        "destination_city": destination_city,
        "options": routes,
        "recommended_option": routes[0],
        "budget_inr": budget_inr,
    }


def suggest_hotels(
    city: str,
    budget_inr: int,
    nights: int,
    experience_profile: str,
    travelers: int,
) -> dict[str, Any]:
    """Return hotel suggestions matched to budget and profile."""
    profile_rules = _match_profile_preference(experience_profile)
    hotels = [deepcopy(hotel) for hotel in HOTELS_DB if hotel["city"].lower() == city.lower()]

    for hotel in hotels:
        total_cost = hotel["nightly_rate_inr"] * nights
        hotel["stay_cost_inr"] = total_cost
        hotel["per_person_cost_inr"] = round(total_cost / max(travelers, 1))
        hotel["within_budget"] = total_cost <= budget_inr
        hotel["profile_fit"] = hotel["style"] in profile_rules["hotel_styles"]

    hotels.sort(
        key=lambda item: (
            not item["profile_fit"],
            not item["within_budget"],
            item["distance_to_venue_km"],
            -item["vip_score"],
        )
    )
    return {
        "city": city,
        "nights": nights,
        "options": hotels,
        "recommended_option": hotels[0] if hotels else None,
    }


def create_experience_plan(
    user_request: str,
    experience_profile: str,
    experience_tier: str,
    event: dict[str, Any],
    ticket: dict[str, Any],
    booking: dict[str, Any],
    travel: dict[str, Any],
    hotel: dict[str, Any] | None,
    budget_inr: int,
    travelers: int,
) -> dict[str, Any]:
    """Create a structured final itinerary."""
    hotel_cost = hotel["stay_cost_inr"] if hotel else 0
    travel_cost = travel["recommended_option"]["estimated_cost_inr"] * travelers
    ticket_cost = ticket["total_cost_inr"]
    estimated_total = hotel_cost + travel_cost + ticket_cost
    buffer = max(budget_inr - estimated_total, 0)

    itinerary = [
        f"Arrive in {event['city']} one day before the match via {travel['recommended_option']['mode']}.",
        f"Check in at {hotel['name']} in {hotel['area']}." if hotel else "Skip hotel booking and travel same day.",
        f"Reach {event['venue']} 90 minutes before start using priority entry guidance.",
        "Keep post-match traffic buffer of 45 to 60 minutes before return transfer.",
    ]

    extras = {
        "vip": ["Lounge access", "Private transfer suggestion", "Fine-dining dinner reservation idea"],
        "budget": ["Local train option for return", "Street-food shortlist", "Merchandise cap recommendation"],
        "family": ["Kid-friendly seating priority", "Early stadium entry", "Nearby family dining"],
        "solo fan": ["Fan-zone meetup suggestion", "Compact hotel option", "Fast-entry routing"],
    }

    return {
        "request": user_request,
        "profile": experience_profile,
        "tier": experience_tier,
        "event": event,
        "ticket": ticket,
        "booking": booking,
        "travel": travel["recommended_option"],
        "hotel": hotel,
        "estimated_total_inr": estimated_total,
        "budget_inr": budget_inr,
        "budget_buffer_inr": buffer,
        "itinerary": itinerary,
        "extras": extras.get(experience_profile.lower(), []),
    }
