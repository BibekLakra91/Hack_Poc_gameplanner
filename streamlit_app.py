from __future__ import annotations

import streamlit as st

from app.planner import format_final_plan, run_demo_orchestration


st.set_page_config(
    page_title="IPL Final Experience Planner",
    page_icon="cricket",
    layout="wide",
)

st.title("IPL Final Experience Planner")
st.caption("Google ADK multi-agent demo with mock booking, travel, and hotel planning.")

with st.sidebar:
    st.subheader("Trip Inputs")
    request = st.text_area(
        "Request",
        value="Plan IPL Final VIP experience for me.",
        height=100,
    )
    budget_inr = st.slider("Budget (INR)", min_value=10000, max_value=250000, value=90000, step=5000)
    source_city = st.selectbox(
        "Source city",
        options=["Delhi", "Bengaluru", "Ahmedabad", "Pune", "Hyderabad"],
    )
    experience_tier = st.selectbox("Experience tier", options=["Budget", "Standard", "VIP"], index=2)
    experience_profile = st.selectbox("Plan profile", options=["VIP", "Budget", "Family", "Solo Fan"], index=0)
    customer_name = st.text_input("Traveler name", value="Demo User")
    generate = st.button("Generate Plan", type="primary", use_container_width=True)


def show_kpis(result: dict) -> None:
    final_plan = result["final_plan"]
    ticket = final_plan["ticket"]
    hotel = final_plan["hotel"]
    travel = final_plan["travel"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Plan Type", final_plan["profile"])
    c2.metric("Ticket", ticket["category"])
    c3.metric("Estimated Total", f"INR {final_plan['estimated_total_inr']:,}")
    c4.metric("Confirmation", final_plan["booking"]["confirmation_id"])

    d1, d2, d3 = st.columns(3)
    d1.metric("Travel Mode", travel["mode"])
    d2.metric("Hotel", hotel["name"] if hotel else "None")
    d3.metric("Budget Left", f"INR {final_plan['budget_buffer_inr']:,}")


if generate:
    result = run_demo_orchestration(
        request=request,
        budget_inr=budget_inr,
        source_city=source_city,
        experience_profile=experience_profile,
        experience_tier=experience_tier,
        customer_name=customer_name,
    )

    agent_meta = result["agents"]
    badge = "ADK agents ready"
    if not agent_meta.get("available"):
        badge = "ADK package not installed yet"
    elif not agent_meta.get("model_enabled"):
        badge = "ADK agents defined, OpenAI key not set"

    st.success(badge)
    show_kpis(result)

    left, right = st.columns([1.4, 1.0])

    with left:
        st.subheader("Final itinerary output")
        st.markdown(f"```text\n{format_final_plan(result)}\n```")

        st.subheader("Agent flow")
        st.markdown(
            """
            `User request`
            -> `Orchestrator`
            -> `Intent Agent`
            -> `Event Agent`
            -> `Booking Agent`
            -> `Travel Agent`
            -> `Hotel Agent`
            -> `Experience Agent`
            -> `Final plan`
            """
        )

    with right:
        st.subheader("Mock ticket inventory")
        st.dataframe(result["ticket_result"]["ticket_inventory"], use_container_width=True, hide_index=True)

        st.subheader("Mock hotel data")
        st.dataframe(result["hotel_result"]["options"], use_container_width=True, hide_index=True)

        st.subheader("Mock booking")
        st.json(result["booking_result"])
else:
    st.info("Set your inputs and generate a plan.")
