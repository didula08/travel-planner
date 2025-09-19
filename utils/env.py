import os
from dotenv import load_dotenv

def load_env():
    # Load .env once and set Google key into environment for downstream libs
    load_dotenv()
    serp = os.getenv("SERPAPI_KEY", "")
    google = os.getenv("GOOGLE_API_KEY", "")
    if google:
        os.environ["GOOGLE_API_KEY"] = google
    return serp, google