# Weather & Tools AI Agent (FastAPI + LangChain Gemini)

A FastAPI server exposing weather, date/time, and math endpoints connected to a LangChain Gemini AI agent with follow-up conversation memory.

## Files

- `api.py` — FastAPI backend on `http://127.0.0.1:8000`
  - `GET /datetime` — returns current date and time
  - `GET /add?a=15&b=27` — adds two integers
  - `GET /weather?city=London` — fetches current weather from OpenWeatherMap
  - `GET /health` — health check
- `mains.py` — Gemini AI agent (`gemini-3.1-flash-lite-preview`) whose tools call the FastAPI endpoints on `http://localhost:8000` via `call_fastapi(...)`
- `.env.example` — template for required API keys

## Setup

1. Install dependencies:
   ```powershell
   pip install fastapi uvicorn requests python-dotenv langchain langchain-google-genai langgraph
   ```

2. Create a `.env` file based on `.env.example`:
   ```env
   GOOGLE_API_KEY="your_google_gemini_api_key"
   OPENWEATHER_API_KEY="your_openweather_api_key"
   ```

## Run

1. Start the FastAPI server:
   ```powershell
   python api.py
   ```
   Swagger docs: `http://localhost:8000/docs`

2. In a second terminal, run the agent:
   ```powershell
   python mains.py
   ```
   Type `new` to start a new conversation, or `exit` to quit.
