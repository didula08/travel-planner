from agno.agent import Agent
from agno.models.google import Gemini

def build_planner() -> Agent:
    return Agent(
        name="Planner",
        instructions=[
            "Gather details about the user's travel preferences and budget.",
            "Create a detailed itinerary with scheduled activities and estimated costs.",
            "Ensure the itinerary includes transportation options and travel time estimates.",
            "Optimize the schedule for convenience and enjoyment.",
            "Present the itinerary in a structured format."
        ],
        model=Gemini(id="gemini-2.0-flash"),
        add_datetime_to_instructions=True,
    )
from agno.agent import Agent
from agno.models.google import Gemini

def build_planner() -> Agent:
    return Agent(
        name="Planner",
        instructions=[
            "Gather details about the user's travel preferences and budget.",
            "Create a detailed itinerary with scheduled activities and estimated costs.",
            "Ensure the itinerary includes transportation options and travel time estimates.",
            "Optimize the schedule for convenience and enjoyment.",
            "Present the itinerary in a structured format."
        ],
        model=Gemini(id="gemini-2.0-flash"),   # <-- changed
        add_datetime_to_instructions=True,
    )
