from agents import Agent, Runner, function_tool,WebSearchTool
from pydantic import BaseModel
from typing import List

class FlightOption(BaseModel):
    airline: str
    price: str
    link: str

class FlightSearchOutput(BaseModel):
    flights: List[FlightOption]

flight_booking_agent = Agent(
    name="flight_booking",
    instructions=(
        "You are a flight booking agent.you help users to find flights based on users preferences. "
        "When giving results, always return the official booking page URL "
        "instead of just writing 'via Trip.com' or 'via Air India'."
        "give top 3 flight results only."
    ),
    tools=[WebSearchTool()],
    output_type= FlightSearchOutput
)
