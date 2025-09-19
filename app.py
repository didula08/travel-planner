import json
import streamlit as st
from datetime import date
from functools import lru_cache

from utils.env import load_env
from services.formatting import format_datetime
from services.flights import (
    fetch_flights,
    extract_cheapest_flights,
    get_booking_link_from_departure_token,
)
from agents.researcher import build_researcher
from agents.planner import build_planner
from agents.hotels import build_hotels_and_restaurants

# -------------------------
# Streamlit Page Config
# -------------------------
st.set_page_config(page_title="🌍 AI Travel Planner", layout="wide")
st.markdown(
    """
    <style>
        .title { text-align: center; font-size: 36px; font-weight: bold; color: #ff5733; }
        .subtitle { text-align: center; font-size: 20px; color: #555; }
        .stSlider > div { background-color: #f9f9f9; padding: 10px; border-radius: 10px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<h1 class="title">✈️ AI-Powered Travel Planner</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Plan your dream trip with AI! Get personalized recommendations for flights, hotels, and activities.</p>',
    unsafe_allow_html=True,
)

# -------------------------
# User Inputs
# -------------------------
st.markdown("### 🌍 Where are you headed?")
source = st.text_input("🛫 Departure City (IATA Code):", "BOM")
destination = st.text_input("🛬 Destination (IATA Code):", "DEL")

st.markdown("### 📅 Plan Your Adventure")
num_days = st.slider("🕒 Trip Duration (days):", 1, 14, 5)
travel_theme = st.selectbox(
    "🎭 Select Your Travel Theme:",
    ["💑 Couple Getaway", "👨‍👩‍👧‍👦 Family Vacation", "🏔️ Adventure Trip", "🧳 Solo Exploration"],
)

st.markdown("---")
st.markdown(
    f"""
    <div style="text-align:center; padding:15px; background-color:#ffecd1; border-radius:10px; margin-top:20px;">
        <h3>🌟 Your {travel_theme} to {destination} is about to begin! 🌟</h3>
        <p>Let's find the best flights, stays, and experiences for your unforgettable journey.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

activity_preferences = st.text_area(
    "🌍 What activities do you enjoy?", "Relaxing on the beach, exploring historical sites"
)
departure_date = st.date_input("Departure Date", value=date.today())
return_date = st.date_input("Return Date", value=date.today())

# -------------------------
# Sidebar
# -------------------------
st.sidebar.title("🌎 Travel Assistant")
st.sidebar.subheader("Personalize Your Trip")
budget = st.sidebar.radio("💰 Budget Preference:", ["Economy", "Standard", "Luxury"])
flight_class = st.sidebar.radio("✈️ Flight Class:", ["Economy", "Business", "First Class"])
hotel_rating = st.sidebar.selectbox("🏨 Preferred Hotel Rating:", ["Any", "3⭐", "4⭐", "5⭐"])

st.sidebar.subheader("🎒 Packing Checklist")
packing_list = {
    "👕 Clothes": True,
    "🩴 Comfortable Footwear": True,
    "🕶️ Sunglasses & Sunscreen": False,
    "📖 Travel Guidebook": False,
    "💊 Medications & First-Aid": True,
}
for item, checked in packing_list.items():
    st.sidebar.checkbox(item, value=checked)

st.sidebar.subheader("🛂 Travel Essentials")
visa_required = st.sidebar.checkbox("🛃 Check Visa Requirements")
travel_insurance = st.sidebar.checkbox("🛡️ Get Travel Insurance")
currency_converter = st.sidebar.checkbox("💱 Currency Exchange Rates")

# -------------------------
# Load API Keys
# -------------------------
SERPAPI_KEY, GOOGLE_API_KEY = load_env()

if not SERPAPI_KEY:
    st.error("❌ SERPAPI_KEY is missing. Add it to your `.env` file.")
    st.stop()
if not GOOGLE_API_KEY:
    st.error("❌ GOOGLE_API_KEY is missing. Add it to your `.env` file.")
    st.stop()

# -------------------------
# Agents
# -------------------------
researcher = build_researcher(SERPAPI_KEY)
planner = build_planner()
hotels_agent = build_hotels_and_restaurants(SERPAPI_KEY)

# -------------------------
# Cache flight requests
# -------------------------
@st.cache_data(show_spinner=False, ttl=600)
def _fetch_flights_cached(serp_key, src, dst, d_out, d_ret):
    return fetch_flights(serp_key, src, dst, d_out, d_ret)

# -------------------------
# Main Action
# -------------------------
if st.button("🚀 Generate Travel Plan"):
    # Flights
    with st.spinner("✈️ Fetching best flight options..."):
        try:
            base_params = {
                "engine": "google_flights",
                "departure_id": source,
                "arrival_id": destination,
                "outbound_date": str(departure_date),
                "return_date": str(return_date),
                "currency": "INR",
                "hl": "en",
            }
            flight_data = _fetch_flights_cached(
                SERPAPI_KEY, source, destination, departure_date, return_date
            )
            if "error" in flight_data:
                st.error(f"SerpApi error: {flight_data['error']}")
                cheapest_flights = []
            else:
                cheapest_flights = extract_cheapest_flights(flight_data)
        except Exception as e:
            cheapest_flights = []
            st.error(f"Flight search failed: {e}")

    # Research
    with st.spinner("🔍 Researching best attractions & activities..."):
        research_prompt = (
            f"Research the best attractions and activities in {destination} for a {num_days}-day {travel_theme.lower()} trip. "
            f"The traveler enjoys: {activity_preferences}. Budget: {budget}. Flight Class: {flight_class}. "
            f"Hotel Rating: {hotel_rating}. Visa Requirement: {visa_required}. Travel Insurance: {travel_insurance}."
        )
        research_results = researcher.run(research_prompt, stream=False)
        research_text = getattr(research_results, "content", str(research_results))

    # Hotels & Restaurants
    with st.spinner("🏨 Searching for hotels & restaurants..."):
        hotel_restaurant_prompt = (
            f"Find the best hotels and restaurants near popular attractions in {destination} for a {travel_theme.lower()} trip. "
            f"Budget: {budget}. Hotel Rating: {hotel_rating}. Preferred activities: {activity_preferences}."
        )
        hotel_restaurant_results = hotels_agent.run(hotel_restaurant_prompt, stream=False)
        hotels_text = getattr(hotel_restaurant_results, "content", str(hotel_restaurant_results))

    # Planner
    with st.spinner("🗺️ Creating your personalized itinerary..."):
        planning_prompt = (
            f"Based on the following data, create a {num_days}-day itinerary for a {travel_theme.lower()} trip to {destination}. "
            f"The traveler enjoys: {activity_preferences}. Budget: {budget}. Flight Class: {flight_class}. Hotel Rating: {hotel_rating}. "
            f"Visa Requirement: {visa_required}. Travel Insurance: {travel_insurance}. Research: {research_text}. "
            f"Flights: {json.dumps(cheapest_flights)}. Hotels & Restaurants: {hotels_text}."
        )
        itinerary = planner.run(planning_prompt, stream=False)
        itinerary_text = getattr(itinerary, "content", str(itinerary))

    # -------------------------
    # UI Output
    # -------------------------
    st.subheader("✈️ Cheapest Flight Options")
    if cheapest_flights:
        cols = st.columns(len(cheapest_flights))
        for idx, flight in enumerate(cheapest_flights):
            with cols[idx]:
                airline_logo = flight.get("airline_logo", "")
                flights_info = flight.get("flights") or []
                price = flight.get("price", "N/A")
                total_duration = flight.get("total_duration", "N/A")

                dep = flights_info[0].get("departure_airport", {}) if flights_info else {}
                arr = flights_info[-1].get("arrival_airport", {}) if flights_info else {}
                airline_name = flights_info[0].get("airline") if flights_info else "Unknown Airline"
                departure_time = format_datetime(dep.get("time", "N/A"))
                arrival_time = format_datetime(arr.get("time", "N/A"))

                # Build booking link
                departure_token = flight.get("departure_token", "")
                booking_link = get_booking_link_from_departure_token(
                    SERPAPI_KEY, base_params, departure_token, index=idx
                )

                st.markdown(
                    f"""
                    <div style="border:2px solid #ddd; border-radius:10px; padding:15px; text-align:center;
                                box-shadow:2px 2px 10px rgba(0,0,0,0.1); background-color:#f9f9f9; margin-bottom:20px;">
                        {('<img src="'+airline_logo+'" width="100" alt="Flight Logo" />') if airline_logo else ''}
                        <h3 style="margin:10px 0;">{airline_name}</h3>
                        <p><strong>Departure:</strong> {departure_time}</p>
                        <p><strong>Arrival:</strong> {arrival_time}</p>
                        <p><strong>Duration:</strong> {total_duration} min</p>
                        <h2 style="color:#008000;">💰 {price}</h2>
                        <a href="{booking_link}" target="_blank" style="display:inline-block; padding:10px 20px; font-size:16px;
                            font-weight:bold; color:#fff; background-color:#007bff; text-decoration:none; border-radius:5px; margin-top:10px;">
                            🔗 Book Now
                        </a>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
    else:
        st.warning("⚠️ No flight data available.")

    st.subheader("🏨 Hotels & Restaurants")
    st.write(hotels_text)

    st.subheader("🗺️ Your Personalized Itinerary")
    st.write(itinerary_text)

    st.success("✅ Travel plan generated successfully!")
