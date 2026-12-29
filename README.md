# Weather AI Agent & FastAPI Tools Project

A complete AI Weather & Utility Assistant built with **FastAPI**, **LangChain**, **LangGraph**, and **Google Gemini (`gemini-3.1-flash-lite-preview`)**.

The project connects a conversational Gemini AI agent (`mains.py`) to a local FastAPI backend (`api.py`) running on `http://localhost:8000`. Whenever you ask a question, the LLM decides which FastAPI endpoint tool to call, fetches real data, and replies in simple English—with **multi-turn conversation memory** so you can ask follow-up questions about previous answers.

---

## Project Structure

```text
weather api/
├── api.py          # FastAPI backend server exposing tool endpoints on port 8000
├── mains.py        # Gemini AI agent client that calls FastAPI endpoints as tools
├── .env            # Local secret API keys (NOT pushed to GitHub)
├── .env.example    # Template showing required environment variable names
├── .gitignore      # Excludes .env, __pycache__/, virtual envs, and IDE folders
└── README.md       # Project documentation
```

---

## How It Works

```text
User (Terminal)
     │
     ▼
mains.py  ──►  LangChain Gemini Agent (gemini-3.1-flash-lite-preview)
     │              │  Uses InMemorySaver for follow-up conversation memory
     │              │  Chooses the right @tool based on your question:
     │              ├── get_weather(city)       ──►  GET http://localhost:8000/weather?city=<city>
     │              ├── get_current_datetime()  ──►  GET http://localhost:8000/datetime
     │              └── add_numbers(a, b)       ──►  GET http://localhost:8000/add?a=<a>&b=<b>
     │                                                        │
     │                                                        ▼
     │                                                     api.py (FastAPI Server)
     │                                                        │  • /weather calls OpenWeatherMap API
     │                                                        │  • /datetime reads local system clock
     │                                                        │  • /add computes a + b
     │◄─────────── Plain-English Answer ◄─────────────────────┘
```

### Step-by-Step Flow

1. **`api.py` starts the FastAPI server** on `http://127.0.0.1:8000` (reachable at `http://localhost:8000`).
2. **`mains.py` initializes the Gemini LLM agent** with:
   - `call_fastapi(endpoint, params=None, base_url="http://localhost:8000")` helper function that builds and executes the endpoint URL using `requests.get(...)`.
   - Three `@tool` functions wrapped around `call_fastapi(...)`:
     - `get_weather(city)`
     - `get_current_datetime()`
     - `add_numbers(a, b)`
   - An `InMemorySaver` checkpointer keyed by a unique `session_id` per chat session.
3. **You ask a question in the terminal** (for example: *"What is the weather in London?"*).
4. **The Gemini LLM chooses the matching tool** (`get_weather("London")`).
5. **`mains.py` calls FastAPI** (`GET http://localhost:8000/weather?city=London`).
6. **`api.py` fetches live data** from OpenWeatherMap and returns JSON.
7. **The agent summarizes the JSON in plain English** and prints `response["messages"][-1].text`.
8. **Follow-up questions work automatically** (for example: *"What should I wear there?"*) because `InMemorySaver` remembers previous turns and tool results.

---

## FastAPI Endpoints

| Method | Endpoint | Query Params | Description | Example Response |
| ------ | -------- | ------------ | ----------- | ---------------- |
| `GET` | `/` | — | Welcome message & list of endpoints | `{"status": "Running", ...}` |
| `GET` | `/health` | — | Health check | `{"status": "healthy", ...}` |
| `GET` | `/datetime` | — | Returns current local date & time | `{"datetime": "29-12-2026 04:56:25 PM"}` |
| `GET` | `/add` | `a` (int), `b` (int) | Adds two integer numbers | `{"result": 42}` |
| `GET` | `/weather` | `city` (str) | Gets live weather from OpenWeatherMap | `{"city": "London", "temperature": "10.03 °C", ...}` |

Interactive Swagger documentation is available while the server is running:  
`http://localhost:8000/docs`

---

## Libraries Used

| Library | Purpose |
| ------- | ------- |
| `fastapi` | Builds the REST API server and endpoints (`/weather`, `/datetime`, `/add`, `/health`) |
| `uvicorn` | ASGI server used to run the FastAPI application on `localhost:8000` |
| `requests` | Makes HTTP requests from `mains.py` to FastAPI, and from `api.py` to OpenWeatherMap |
| `python-dotenv` | Loads `GOOGLE_API_KEY` and `OPENWEATHER_API_KEY` securely from the `.env` file |
| `langchain` | Provides `@tool` decorator and `create_agent` to bind tools to the LLM |
| `langchain-google-genai` | Connects LangChain to Google Gemini (`ChatGoogleGenerativeAI`) |
| `langgraph` | Provides `InMemorySaver` checkpointer for multi-turn conversation memory |
| `os`, `uuid`, `datetime` | Python standard library modules for env vars, chat session IDs, and date/time formatting |

---

## Setup & Installation

1. **Install the required packages:**
   ```powershell
   pip install fastapi uvicorn requests python-dotenv langchain langchain-google-genai langgraph
   ```

2. **Create a `.env` file** (copy `.env.example` and add your real keys):
   ```env
   GOOGLE_API_KEY="your_google_gemini_api_key"
   OPENWEATHER_API_KEY="your_openweather_api_key"
   ```
   - Never commit `.env` to GitHub (already excluded in `.gitignore`).

---

## How to Run

1. **Terminal 1 — Start the FastAPI server:**
   ```powershell
   python api.py
   ```
   The server runs at `http://localhost:8000` (docs at `http://localhost:8000/docs`).  
   > Only run one instance of `api.py` at a time to avoid port `8000` conflicts (`WinError 10048`).

2. **Terminal 2 — Run the AI Agent:**
   ```powershell
   python mains.py
   ```

3. **Commands inside `mains.py`:**
   - Ask any question about weather, date/time, or adding two numbers.
   - Ask follow-up questions about the agent's previous response.
   - Type `new` to clear memory and start a new conversation.
   - Type `exit` (or `quit` / `stop`) to close the agent.

---

## Example Conversation

```text
You: what is the current date and time?
Agent: The current date and time is December 29, 2026, at 4:56:25 PM.

You: add 15 and 27
Agent: The sum of 15 and 27 is 42.

You: What is the weather in London?
Agent: In London, the weather is currently 10.03°C with broken clouds. It feels like 9.02°C, and there is 74% humidity with a wind speed of 5.14 m/s.

You: What should I wear there?
Agent: Since it is around 10°C and feels like 9°C with broken clouds, wear a warm jacket or coat.
```
