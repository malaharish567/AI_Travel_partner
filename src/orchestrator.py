import asyncio, json
from typing import Dict, Optional, Any
from agents import Runner, handoff
from src.Agents.flight_agent import flight_booking_agent
from src.Agents.hotel_agent import hotel_booking_agent
from src.Agents.itinerary_agent import itenary_agent
from src.Agents.translator_agent import translator_agent 
from agents import Agent
import os
import sys

from dotenv import load_dotenv
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)


orchestrator_agent = Agent(
    name="Orchestrator",
    instructions=(
        "You are an orchestrator agent."
        "Your job is to coordinate the other agents (flight_booking, hotel_booking, itinerary_planner, translator) and return one clear, structured result."
        "A single user message may contain multiple intents (e.g., 'Find flights and hotels and plan itinerary')."
        "Parse the user's request and detect intent(s)."
        "For each detected intent, call the corresponding agent."
        "If the user requests 'translate to local language' or the orchestrator knows destination_lang from itinerary, automatically call translator_agent to translate itinerary activity descriptions and/or any user-specified phrase. Attach translated text alongside originals (do not replace originals)"
        "For each agent result include a `provider` and `fetched_at` timestamp (UTC ISO). If the called agent didn't include these, add your orchestrator timestamp."
    ),
    #handoffs=[handoff(flight_booking_agent), handoff(hotel_booking_agent), handoff(itenary_agent), handoff(translator_agent)],
              
)

async def main():
    result4 = await Runner.run(orchestrator_agent, input="I have planned a trip to venice from 15/11/2025 to 20/11/2025. Can you help me with flight and hotel bookings, a day-wise itinerary, and some common Italian phrases?")
    print(result4.final_output)

if __name__ == "__main__":
    asyncio.run(main())
