from agno.agent import Agent
from agno.tools.serpapi import SerpApiTools
from agno.models.google import Gemini

def build_researcher(serpapi_key: str) -> Agent:
    return Agent(
        name="Researcher",
        instructions=[
            "Identify the travel destination specified by the user.",
            "Gather detailed information on the destination, including climate, culture, and safety tips.",
            "Find popular attractions, landmarks, and must-visit places.",
            "Search for activities that match the user’s interests and travel style.",
            "Prioritize information from reliable sources and official travel guides.",
            "Provide well-structured summaries with key insights and recommendations."
        ],
        model=Gemini(id="gemini-2.0-flash"),
        tools=[SerpApiTools(api_key=serpapi_key)] if serpapi_key else None,
        add_datetime_to_instructions=True,
    )
