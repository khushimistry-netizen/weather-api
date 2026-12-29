import os
import uuid
import requests

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver


# ==================================
# 1. Load API Keys & FastAPI URL
# ==================================

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY is missing in .env")

API_BASE_URL = "http://localhost:8000"


# ==================================
# 2. Helper Function to Call FastAPI
# ==================================

def call_fastapi(
    endpoint: str,
    params: dict | None = None,
    base_url: str = API_BASE_URL
) -> str:
    """
    Execute a FastAPI endpoint URL on base_url (default: http://localhost:8000)
    with optional query parameters.
    """
    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        return str(response.json())

    except requests.exceptions.ConnectionError:
        return (
            f"Error: Could not connect to {base_url}. "
            "Make sure the FastAPI server is running (python api.py)."
        )
    except requests.exceptions.Timeout:
        return f"Error: Request to {url} timed out."
    except requests.exceptions.HTTPError as e:
        detail = e.response.text if e.response is not None else str(e)
        return f"API error ({e.response.status_code}): {detail}"
    except requests.exceptions.RequestException as e:
        return f"Request error: {e}"


# ==================================
# 3. Create Tools Connected to FastAPI
# ==================================

@tool
def get_weather(city: str) -> str:
    """
    Get current weather information for a given city
    by calling the FastAPI /weather endpoint.
    Input should be a city name.
    """
    return call_fastapi("/weather", params={"city": city}, base_url=API_BASE_URL)


@tool
def get_current_datetime() -> str:
    """
    Get the current date and time
    by calling the FastAPI /datetime endpoint.
    """
    return call_fastapi("/datetime", base_url=API_BASE_URL)


@tool
def add_numbers(a: int, b: int) -> str:
    """
    Add two integers together
    by calling the FastAPI /add endpoint.
    """
    return call_fastapi("/add", params={"a": a, "b": b}, base_url=API_BASE_URL)


# ==================================
# 4. Initialize Gemini LLM
# ==================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite-preview",
    google_api_key=GOOGLE_API_KEY,
    temperature=0,
    timeout=30,
    max_retries=2
)


# ==================================
# 5. Create LangChain Agent
# ==================================

checkpointer = InMemorySaver()

agent = create_agent(
    model=llm,
    tools=[get_weather, get_current_datetime, add_numbers],
    checkpointer=checkpointer,
    system_prompt="""
    You are a helpful AI assistant.

    You have access to three tools connected to FastAPI on localhost:8000:
    - get_weather: to get current weather for a city. For multiple cities, call it for each city.
    - get_current_datetime: to get the current date and time.
    - add_numbers: to add two integer numbers.

    Always use the appropriate tool instead of guessing.
    Answer follow-up questions using the conversation history and previous tool results.
    Explain your answers in simple English.
    Do not invent weather information.
    """
)


# ==================================
# 6. Run Agent
# ==================================

def ask_agent(question: str, session_id: str = "default") -> str:
    """Send a question to the LLM agent and return its plain-text answer."""
    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question
                }
            ]
        },
        config={"configurable": {"thread_id": session_id}}
    )
    return response["messages"][-1].text


def main():
    session_id = str(uuid.uuid4())

    print("================================")
    print("       WEATHER & TOOLS AGENT")
    print("================================")
    print(f"Connected FastAPI server: {API_BASE_URL}")
    print("Ask about the weather, current date/time, or adding two numbers.")
    print("Type 'new' to start a new chat, or 'exit' to stop.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit", "stop"]:
            print("Agent: Goodbye!")
            break

        if question.lower() == "new":
            session_id = str(uuid.uuid4())
            print("Agent: Started a new conversation.")
            continue

        if not question:
            continue

        try:
            final_answer = ask_agent(question, session_id=session_id)
            print("\nAgent:", final_answer)

        except Exception as e:
            print("\nError:", e)


if __name__ == "__main__":
    main()
