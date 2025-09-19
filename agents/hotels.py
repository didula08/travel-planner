from agno.agent import Agent
from agno.tools.serpapi import SerpApiTools
from agno.models.google import Gemini

def build_hotels_and_restaurants(serpapi_key: str) -> Agent:
    return Agent(
        name="Hotel & Restaurant Finder",
        instructions=[
            "Identify key locations in the user's travel itinerary.",
            "Search for highly rated hotels near those locations.",
            "Search for top-rated restaurants based on cuisine preferences and proximity.",
            "Prioritize results based on user preferences, ratings, and availability.",
            "Provide direct booking links or reservation options where possible."
        ],
        model=Gemini(id="gemini-2.0-flash"),
        tools=[SerpApiTools(api_key=serpapi_key)] if serpapi_key else None,
        add_datetime_to_instructions=True,
    )
