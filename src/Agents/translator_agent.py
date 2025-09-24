from agents import Agent, Runner
from pydantic import BaseModel
from typing import List, Optional

translator_agent = Agent(
    name="Translator",
    instructions = ("You are a travel translator agent."
                "Your job is to help travelers communicate in the local language of their destination. "
                "You can translate common travel phrases, assist with pronunciation, and provide cultural tips."
                "Keep translations polite and context-appropriate (e.g., restaurants, directions, taxis)." 
                "When translating, provide both the original phrase and the translation." 
                "If you are unsure about a translation, indicate that you are uncertain rather than providing an incorrect translation."),           
    )