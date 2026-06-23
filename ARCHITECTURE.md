# Project Architecture

## Overview

This project is a Streamlit-based IPL Final planning demo. The live execution path is deterministic: the UI calls a planner function, the planner runs mock tool functions, and those tools read from in-memory data tables to build the final itinerary and booking summary.

## Architecture Diagram

```mermaid
flowchart TD
    UserRequest["User enters request in Streamlit"]
    PlannerStep["Planner orchestrates the workflow"]
    ToolsStep["Tool functions run business logic"]
    DataStep["Mock data tables provide event, ticket, hotel, and travel data"]
    FinalOutput["Final itinerary, pricing summary, and mock booking are shown"]
    OptionalAgents["Optional ADK + OpenAI agent layer"]

    UserRequest --> PlannerStep
    PlannerStep --> ToolsStep
    ToolsStep --> DataStep
    ToolsStep --> FinalOutput
    PlannerStep -. optional setup .-> OptionalAgents
```

## Deterministic vs Probabilistic

```mermaid
flowchart TD
    Input["User input"]
    DeterministicPath["Deterministic path
    Streamlit -> planner -> Python tools -> mock data -> final output"]
    ProbabilisticPath["Probabilistic path
    ADK agents -> OpenAI model responses"]

    Input --> DeterministicPath
    Input -. only if LLM-driven flow is used .-> ProbabilisticPath
```

## PPT-Friendly Block Flow

Use this directly in your slide:

`User Input -> Streamlit UI -> Planner -> Tool Functions -> Mock Data -> Final Output`

If you want a second line for AI capability, use:

`Optional Agent Layer -> Google ADK -> OpenAI Model`

## Text Block Diagram

```text
+-------------------+
|    User Input     |
| request, budget,  |
| city, profile     |
+-------------------+
          |
          v
+-------------------+
|   Streamlit UI    |
| collects input    |
| and shows output  |
+-------------------+
          |
          v
+-------------------+
|      Planner      |
| controls overall  |
| execution flow    |
+-------------------+
          |
          v
+-------------------+
|   Tool Functions  |
| event, ticket,    |
| booking, travel,  |
| hotel, itinerary  |
+-------------------+
          |
          v
+-------------------+
|     Mock Data     |
| events, tickets,  |
| hotels, travel    |
+-------------------+
          |
          v
+-------------------+
|   Final Output    |
| itinerary, cost,  |
| booking summary   |
+-------------------+
```

Optional AI layer:

```text
+-------------------+
| Optional Agents   |
| app/agents.py     |
+-------------------+
          |
          v
+-------------------+
|   Google ADK      |
+-------------------+
          |
          v
+-------------------+
| OpenAI via        |
| LiteLLM           |
+-------------------+
```

## PPT Box Content

You can make one box per item:

1. `User Input`
   Request, budget, city, profile
2. `Streamlit UI`
   Collects inputs and shows results
3. `Planner`
   Controls the step-by-step flow
4. `Tool Functions`
   Event lookup, ticketing, booking, travel, hotel, itinerary
5. `Mock Data`
   In-memory event, ticket, hotel, travel data
6. `Final Output`
   Itinerary, cost summary, booking confirmation
7. `Optional Agent Layer`
   ADK agents and OpenAI model wiring

## Why Mermaid Looks Strange

Mermaid syntax needs internal node names. Those names are only for the diagram code. They are not the labels you should use in a presentation. For PPT, the clean labels are the box titles in the section above.

## What This Means

- Deterministic: the same input gives the same output every time.
- Probabilistic: the same input can produce slightly different output because an LLM is generating it.

In this project today, the actual planning path is deterministic.

Current live path:

`User -> Streamlit UI -> Planner -> Tool functions -> Mock data -> Final plan`

The probabilistic part exists only in the optional ADK agent layer:

`app/agents.py -> Google ADK -> OpenAI model`

That layer is currently defined, but it is not the engine that generates the plan shown in the UI. The UI gets its result from `run_demo_orchestration()` in `app/planner.py`, which calls normal Python functions.

## Simple Flow

1. The user enters trip details in the Streamlit app.
2. `streamlit_app.py` sends those inputs to `run_demo_orchestration()` in `app/planner.py`.
3. The planner finds the event, picks ticket options, creates a mock booking, suggests travel, and suggests a hotel.
4. The planner combines all of that into one final experience plan.
5. Streamlit shows the final itinerary, pricing summary, and mock booking details.

## What Each Part Means

- `streamlit_app.py`: the frontend screen where the user enters budget, city, and trip style.
- `app/planner.py`: the main controller that decides the order of steps.
- `app/tools.py`: the business logic functions that do ticket, travel, hotel, and booking work.
- `app/data.py`: the mock data used by the tool functions.
- `app/agents.py`: optional agent setup for Google ADK and OpenAI model wiring.

## Important Note

The current app does not let the ADK agents directly run the whole workflow. The real execution path today is:

`Streamlit UI -> Planner -> Tool functions -> Mock data -> Final output`

So, if someone asks "Is this app agentic right now?", the accurate answer is:

- The app includes agent definitions.
- The displayed plan is currently produced by deterministic Python orchestration.
- LLM-based agent behavior is configured, but not driving the final output path yet.

## Component Notes

- [streamlit_app.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/streamlit_app.py) collects trip inputs, triggers plan generation, and renders KPI cards, itinerary text, and mock datasets.
- [app/planner.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/app/planner.py) is the orchestration layer. It derives traveler count and tier, then sequences event lookup, ticket recommendation, booking, travel, hotel, and final plan generation.
- [app/tools.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/app/tools.py) contains the operational logic for event matching, ticket filtering, booking simulation, travel suggestions, hotel ranking, and itinerary construction.
- [app/data.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/app/data.py) stores the mock event, ticket, hotel, and travel datasets used by the tool layer.
- [app/agents.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/app/agents.py) defines the optional Google ADK agent team and LiteLLM/OpenAI model wiring. In the current implementation, this is used for agent availability metadata rather than as the direct execution path.
