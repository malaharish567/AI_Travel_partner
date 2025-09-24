from agents import Agent, Runner, function_tool, Tool, WebSearchTool
from pydantic import BaseModel
from typing import List 


class HotelOption(BaseModel):
    name: str
    price_per_night: str
    link: str

class HotelSearchOutput(BaseModel):
    hotels: List[HotelOption]
    

hotel_booking_agent = Agent(
    name="hotel_booking",
    instructions=(
        "You are an hotel booking agent,you help user to book hotels based on their preferences."
        "when you give results, always return the official booking page URL "
    ),
    tools=[WebSearchTool()],
    output_type= HotelSearchOutput
)