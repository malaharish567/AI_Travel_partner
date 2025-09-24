from agents import Agent, Runner, function_tool
from pydantic import BaseModel
from typing import List, Optional


class Activity(BaseModel):
    time: str
    description: str
    location: Optional[str] = None

class DayPlan(BaseModel):
    date: str
    activities: List[Activity]

class ItineraryOutput(BaseModel):
    days: List[DayPlan]

itenary_agent = Agent(
    name="itenary_planner",
    instructions=("You are an itinerary planner agent. "
        "You create personalized day-by-day travel itineraries based on the user’s location, trip dates, and preferences. "
        "Each itinerary must include a list of activities with fields: "
        "time (string, e.g., '09:00 AM'), description (string, activity details), and location (string, venue or place). "
        "Make sure the plan is realistic (include meals, sightseeing, relaxation time) and ordered chronologically. "
        "Always return the output in structured JSON format."
    ),
    #tools=[suggest_day_plan],
    output_type=ItineraryOutput
)