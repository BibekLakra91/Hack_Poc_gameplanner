# Project Architecture

## Overview

This project is a Streamlit-based IPL Final planning demo. The live execution path is deterministic: the UI calls a planner function, the planner runs mock tool functions, and those tools read from in-memory data tables to build the final itinerary and booking summary.

## System Design Summary

The current codebase is a single-process demo application with four main technical layers:

- Presentation layer: Streamlit UI in [streamlit_app.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/streamlit_app.py)
- Orchestration layer: planning workflow in [app/planner.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/app/planner.py)
- Domain logic layer: event, ticket, booking, travel, hotel, and itinerary functions in [app/tools.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/app/tools.py)
- Data layer: in-memory mock datasets in [app/data.py](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/app/data.py)

Important accuracy note:

- There is no live database in the current implementation.
- "Database" in the current-state diagram refers to mock in-memory Python lists acting as a stand-in for persistent storage.
- The optional ADK/OpenAI agent layer is configured, but it is not the primary execution engine for the final plan shown in the UI.

## Current-State Technical Block Diagram

```mermaid
flowchart LR
    User["User / Demo Operator"]
    UI["Streamlit UI\nstreamlit_app.py"]
    Planner["Planner / Orchestration\napp/planner.py"]
    Tools["Business Logic Tools\napp/tools.py"]
    MockDB["Mock Data Layer\napp/data.py\nEVENTS_DB / TICKETS_DB / HOTELS_DB / TRAVEL_DB"]
    AgentMeta["Optional Agent Setup\napp/agents.py"]
    Output["Rendered Plan\nItinerary, KPIs, Booking JSON, Inventory Tables"]

    User --> UI
    UI --> Planner
    Planner --> Tools
    Tools --> MockDB
    Planner -. agent availability metadata .-> AgentMeta
    Tools --> Planner
    Planner --> UI
    UI --> Output
```

## Production-Style System Design Diagram

Use this when you need a technical architecture slide that explicitly shows database and external components.

```mermaid
flowchart LR
    User["User"]
    WebUI["Web UI\nStreamlit or React frontend"]
    API["Application Layer\nPlanner / Orchestrator API"]
    Rules["Business Services\nEvent, Ticket, Booking, Travel, Hotel, Experience"]
    AgentLayer["Optional AI Agent Layer\nGoogle ADK + OpenAI via LiteLLM"]
    Cache["Cache / Session Store\nRedis"]
    AppDB["Operational Database\nPostgreSQL / MySQL"]
    Search["Search / Recommendation Index\nOptional"]
    External["External Provider APIs\nTicketing, Hotels, Flights, Payments, Maps, Notifications"]
    Obs["Observability\nLogs, Metrics, Traces"]

    User --> WebUI
    WebUI --> API
    API --> Rules
    API --> AgentLayer
    API --> Cache
    Rules --> AppDB
    Rules --> Search
    Rules --> External
    AgentLayer --> Rules
    API --> Obs
    Rules --> Obs
    AgentLayer --> Obs
```

## Current vs Production Data Layer

### Current demo

- Event inventory: `EVENTS_DB`
- Ticket inventory: `TICKETS_DB`
- Hotel options: `HOTELS_DB`
- Travel routes: `TRAVEL_DB`
- Booking persistence: not stored persistently, generated as mock response at runtime

### Production version

- `events` table for event master data
- `ticket_inventory` table for categories, price, inventory, and availability state
- `hotels` table for hotel metadata, area, amenities, and rate plans
- `travel_routes` table or provider integration for route inventory and price estimates
- `bookings` table for booking status, traveler identity, confirmation IDs, and audit timestamps
- `users` table for customer profile, preferences, and saved trips
- `payments` table for transaction state if real checkout is added

## Component Responsibilities

### Presentation layer

- Captures request, budget, traveler profile, source city, and customer name
- Calls `run_demo_orchestration()`
- Renders KPIs, itinerary text, booking JSON, ticket inventory, and hotel table

### Orchestration layer

- Normalizes profile and tier
- Executes the planning sequence in a fixed order
- Combines responses into one final result object for the UI

### Business services

- `find_events()`: identifies the relevant event
- `check_ticket_options()`: evaluates ticket inventory against budget and traveler profile
- `book_ticket_mock()`: generates mock confirmation data
- `suggest_travel()`: selects a suitable route option
- `suggest_hotels()`: ranks hotel options by profile, distance, and budget
- `create_experience_plan()`: builds the final itinerary and summary

### Data layer

- Provides static demo data for events, tickets, hotels, and travel
- Replaces what would normally be a database plus external provider inventory

### Optional AI layer

- Defines Google ADK agents and model wiring
- Can be used to evolve the demo toward LLM-assisted orchestration
- Is not currently the source of truth for the final displayed plan

## Detailed Component View

```text
+------------------------+
| User / Demo Operator   |
+------------------------+
            |
            v
+------------------------+
| Streamlit Frontend     |
| - form inputs          |
| - KPI cards            |
| - itinerary rendering  |
| - mock data tables     |
+------------------------+
            |
            v
+------------------------+
| Planner / Controller   |
| run_demo_orchestration |
+------------------------+
            |
            v
+------------------------+
| Domain Service Layer   |
| - event lookup         |
| - ticket scoring       |
| - booking simulation   |
| - travel suggestion    |
| - hotel recommendation |
| - itinerary assembly   |
+------------------------+
            |
            v
+------------------------+
| Data Source Layer      |
| Current: app/data.py   |
| Future: SQL database   |
| + provider APIs        |
+------------------------+
```

## Recommended System Design Slide Content

For a PPT or architecture review, use these boxes:

1. `Client Layer`
   User on browser, Streamlit frontend
2. `Application Layer`
   Planner/orchestrator, request handling, response aggregation
3. `Domain Services`
   Event service, ticket service, booking service, travel service, hotel service, experience service
4. `AI Layer`
   Optional ADK agent team, OpenAI model access through LiteLLM
5. `Data Layer`
   Current: mock in-memory datasets
   Future: PostgreSQL or MySQL for events, bookings, hotels, routes, users
6. `External Integrations`
   Ticketing API, hotel API, flight API, payment gateway, notification service
7. `Platform Support`
   Logging, metrics, tracing, secrets management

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
