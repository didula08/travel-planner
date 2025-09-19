# 🌍 AI-Powered Travel Planner (Streamlit + Gemini + SerpApi)

A modular Streamlit app that finds flights with SerpApi (Google Flights), researches places with Gemini via **agno**, and builds a day-by-day itinerary.

## ⚙️ Setup

1. **Python 3.9+**
2. (Optional) Create & activate a virtualenv
3. Install deps:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and paste your keys:
   ```env
   SERPAPI_KEY=your_serpapi_key_here
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## 📁 Project Structure
```text
travel-planner/
├─ app.py
├─ requirements.txt
├─ .env.example
├─ README.md
├─ utils/
│  └─ env.py
├─ services/
│  ├─ flights.py
│  └─ formatting.py
└─ agents/
   ├─ __init__.py
   ├─ researcher.py
   ├─ planner.py
   └─ hotels.py
```

## 🔐 API Keys
- **SerpApi**: https://serpapi.com/manage-api-key
- **Gemini**: https://aistudio.google.com/app/apikey

## ✅ Notes
- SerpApi free tier has limits; flight search may fail without credits.
- Booking links are **best-effort**; Google frequently changes tokens.
- If agno or Gemini libs change, pin versions (see `requirements.txt`).

## 🧩 Customize
- Add caching for calls (`st.cache_data`) to save credits.
- Swap currency from INR to your preference in `services/flights.py`.
- Add filters for non-stop flights, layovers, etc.