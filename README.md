# IPL Final Experience Planner

Agentic AI demo built with Google ADK, OpenAI via LiteLLM, and Streamlit.

## What it does

This app answers requests like:

`Plan IPL Final VIP experience for me.`

It uses a small team of mock agents:

- `Intent Agent`
- `Event Agent`
- `Booking Agent`
- `Travel Agent`
- `Hotel Agent`
- `Experience Agent`
- `Orchestrator Agent`

The planning flow is:

User request -> Orchestrator -> Intent Agent -> Event Agent -> Booking Agent -> Travel Agent -> Hotel Agent -> Experience Agent -> Final plan

## Setup

1. Create a virtual environment.
```bash
C:\Users\user\AppData\Local\Programs\Python\Python313\python.exe -m venv .venv
```
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Add your OpenAI key in `.env`:

```env
OPENAI_API_KEY="your_key_here"
OPENAI_MODEL="gpt-4o-mini"
```

## Run

```bash
streamlit run streamlit_app.py
```

## Notes

- The project uses Google ADK agent definitions.
- Model access is wired through ADK's LiteLLM integration for OpenAI-compatible models.
- All inventory, booking, hotel, and travel actions are mocked.
- Technical block diagrams and system design notes are in [ARCHITECTURE.md](/C:/Users/user/Desktop/ECP%20Hackathon/PoC/ARCHITECTURE.md).
