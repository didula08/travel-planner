from serpapi import GoogleSearch

def fetch_flights(serpapi_key: str, source: str, destination: str, departure_date, return_date, currency: str = "INR"):
    if not serpapi_key:
        raise RuntimeError("SERPAPI_KEY is missing. Set it in your .env")

    # Validate inputs
    for code, label in [(source, "source"), (destination, "destination")]:
        if not code or len(code) != 3:
            raise ValueError(f"Invalid airport code for {label}: {code}")

    params = {
        "engine": "google_flights",
        "departure_id": source.upper(),
        "arrival_id": destination.upper(),
        "outbound_date": str(departure_date),
        "return_date": str(return_date),
        "currency": currency,
        "hl": "en",
        "api_key": serpapi_key
    }
    search = GoogleSearch(params)
    result = search.get_dict()
    print("SerpApi response:", result)  # Debug output
    if not result.get("best_flights"):
        print("No flight results returned. Please check your query parameters.")
    return result

def extract_cheapest_flights(flight_data: dict, top_k: int = 3):
    best = flight_data.get("best_flights", []) or []
    if not best:
        print("Warning: No best flights found in flight data.")
    try:
        best_sorted = sorted(best, key=lambda x: x.get("price", float("inf")))[:top_k]
    except Exception as e:
        print("Error sorting flights:", e)
        best_sorted = best[:top_k]
    for f in best_sorted:
        f.setdefault("price", "N/A")
        f.setdefault("flights", [])
        f.setdefault("total_duration", "N/A")
        f.setdefault("airline_logo", "")
    return best_sorted

def get_booking_link_from_departure_token(serpapi_key: str, base_params: dict, departure_token: str, index: int = 0) -> str:
    if not departure_token:
        print("No departure token provided.")
        return "#"
    params_with_token = dict(base_params)
    params_with_token["departure_token"] = departure_token
    params_with_token["api_key"] = serpapi_key
    try:
        r = GoogleSearch(params_with_token).get_dict()
        bf = (r.get("best_flights") or [])
        if index < len(bf):
            booking_token = bf[index].get("booking_token")
            if booking_token:
                return f"https://www.google.com/travel/flights?tfs={booking_token}"
    except Exception as e:
        print("Error fetching booking link:", e)
    return "#"