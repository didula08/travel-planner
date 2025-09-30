# services/airports.py
import requests
from typing import List, Tuple

def search_airports(serp_key: str, query: str, role: str) -> List[Tuple[str, str]]:
    """
    Return [(label, IATA)] for a free-text query using SerpApi Google Flights Airports.
    role: "departure" or "arrival" (some payloads nest by role).
    """
    if not query or len(query.strip()) < 3:
        return []
    url = "https://serpapi.com/search.json"
    params = {"engine": "google_flights_airports", "q": query.strip(), "api_key": serp_key}

    try:
        r = requests.get(url, params=params, timeout=15)
        data = r.json() if r.ok else {}
    except Exception:
        return []

    out: List[Tuple[str, str]] = []

    def push(code, city, name, country):
        if code and isinstance(code, str) and len(code) == 3:
            label = f"{city} — {name} ({code}), {country}".strip(" ,")
            out.append((label, code))

    airports = data.get("airports")
    # shape A: {"airports":{"departure":[{airport:{id,name},city,country},...], "arrival":[...]}}
    if isinstance(airports, dict):
        for it in (airports.get(role) or []):
            ap = it.get("airport") or {}
            push(ap.get("id"), it.get("city"), ap.get("name"), it.get("country"))

    # shape B: {"airports":[{airport_code:'CMB', airport_name:'...', city:'...', country:'...'}]}
    if isinstance(airports, list) and not out:
        for it in airports:
            push(it.get("airport_code") or it.get("iata"),
                 it.get("city"),
                 it.get("airport_name") or it.get("name"),
                 it.get("country"))

    # shape C: {"results":[{iata:'CMB', name:'...', city:'...', country:'...'}]}
    if not out and isinstance(data.get("results"), list):
        for it in data["results"]:
            push(it.get("iata"), it.get("city"), it.get("name"), it.get("country"))

    # dedupe
    seen, final = set(), []
    for lbl, code in out:
        if code not in seen:
            final.append((lbl, code))
            seen.add(code)
    return final

def resolve_to_iata(serp_key: str, user_text: str, role: str) -> Tuple[str, str]:
    """
    Returns (iata_code, label_for_ui). If user_text is already a 3-letter code,
    return it directly; otherwise pick from search results via UI (caller shows selectbox).
    """
    txt = (user_text or "").strip()
    if len(txt) == 3 and txt.isalpha():
        return txt.upper(), f"({txt.upper()})"
    return "", ""
