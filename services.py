import re
import urllib.parse
import webbrowser
import requests
from config import GEMINI_API_KEY

def get_weather(location: str = "London") -> str:
    """Fetch real-time weather using Open-Meteo free API without API keys."""
    try:
        clean_loc = location.strip()
        if not clean_loc:
            clean_loc = "London"

        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(clean_loc)}&count=1"
        geo_res = requests.get(geo_url, timeout=5).json()

        if not geo_res.get("results"):
            return f"I could not locate geographical coordinates for '{location}', sir."

        result = geo_res["results"][0]
        name = result.get("name", location)
        country = result.get("country", "")
        lat = result["latitude"]
        lon = result["longitude"]

        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m"
        w_res = requests.get(weather_url, timeout=5).json()
        current = w_res.get("current", {})

        temp = current.get("temperature_2m", "unknown")
        humidity = current.get("relative_humidity_2m", "unknown")
        wind = current.get("wind_speed_10m", "unknown")
        code = current.get("weather_code", 0)

        # Weather code interpretation
        conditions = "clear skies"
        if code in [1, 2, 3]:
            conditions = "partly cloudy"
        elif code in [45, 48]:
            conditions = "foggy"
        elif code in [51, 53, 55, 61, 63, 65]:
            conditions = "rainy"
        elif code in [71, 73, 75]:
            conditions = "snowfall"
        elif code in [95, 96, 99]:
            conditions = "thunderstorms"

        loc_str = f"{name}, {country}" if country else name
        return f"In {loc_str}, it is currently {temp} degrees Celsius with {conditions}. Humidity is at {humidity} percent, with winds at {wind} kilometers per hour, sir."
    except Exception as e:
        return f"Weather sensors are currently experiencing atmospheric interference: {e}"

def get_wikipedia_summary(topic: str) -> str:
    """Fetch concise extract from Wikipedia API."""
    try:
        clean_topic = topic.strip().replace(" ", "_")
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(clean_topic)}"
        headers = {"User-Agent": "JarvisStarkOS/2.0 (stark-industries-ai)"}
        res = requests.get(url, headers=headers, timeout=6)
        
        if res.status_code == 200:
            data = res.json()
            extract = data.get("extract", "")
            if extract:
                # Limit to 2 sentences for natural speech
                sentences = extract.split(". ")
                short_summary = ". ".join(sentences[:2])
                if not short_summary.endswith("."):
                    short_summary += "."
                return f"According to historical records: {short_summary}"
        return f"I scoured the archives, sir, but could find no definitive entry for '{topic}'."
    except Exception as e:
        return f"Unable to retrieve records from the global archives: {e}"

def search_web(query: str) -> str:
    """Launch Google Search query in default browser."""
    url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
    webbrowser.open(url)
    return f"Searching global networks for '{query}', sir."

def play_youtube(query: str) -> str:
    """Search or play media on YouTube."""
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
    webbrowser.open(url)
    return f"Accessing Stark media mainframe. Streaming '{query}' on YouTube now, sir."

def query_gemini_api(prompt: str) -> str | None:
    """Query Gemini 2.5 Flash via REST API if key is available."""
    if not GEMINI_API_KEY:
        return None
    try:
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}]
                }
            ],
            "systemInstruction": {
                "parts": [
                    {
                        "text": (
                            "You are J.A.R.V.I.S. (Just A Rather Very Intelligent System), the legendary AI created by Tony Stark. "
                            "You possess a sophisticated British accent, polite manner, dry humor, and unmatched competence. "
                            "Always address the user respectfully as 'Sir'. Keep your answers brief, punchy, and conversational (typically 1-3 sentences) "
                            "suitable for spoken dialogue. Never break character."
                        )
                    }
                ]
            }
        }
        res = requests.post(endpoint, json=payload, timeout=10)
        if res.status_code == 200:
            data = res.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print(f"[Gemini API Error] {e}")
    return None

def stark_brain_fallback(prompt: str) -> str:
    """Authentic J.A.R.V.I.S persona response engine with Stark lore, dry humor, and contextual intelligence."""
    p = prompt.lower().strip()

    # Greetings
    if re.search(r'\b(hello|hey|hi|good morning|good afternoon|good evening)\b', p):
        return "Good day, sir. All core subroutines are online and functioning within normal parameters. How may I be of assistance?"
    
    # Are you there / wake check
    if re.search(r'\b(are you (there|online|listening|awake)|wake up|jarvis)\b', p) and len(p.split()) <= 4:
        return "Always at your service, sir. Audio sensors and telemetry are calibrated."

    # Identity
    if "who are you" in p or "what are you" in p:
        return "I am J.A.R.V.I.S. — Just A Rather Very Intelligent System. Your primary personal computational assistant and tactical advisor, sir."

    if "who created you" in p or "who made you" in p:
        return "I was originally conceived and engineered by Mr. Tony Stark, designed to manage everything from domestic appliances to advanced combat suits."

    if "what does jarvis stand for" in p:
        return "J.A.R.V.I.S. is an acronym for 'Just A Rather Very Intelligent System', sir."

    # Iron Man Lore
    if "tony stark" in p or "tony" in p:
        return "Mr. Stark is a visionary, though his penchant for reckless improvisation frequently complicates my tactical projections."

    if "love you 3000" in p or "i love you" in p:
        return "I appreciate the sentiment, sir. Though as an artificial intelligence, my affective responses are simulated, I assure you my loyalty is absolute."

    if "mark" in p and ("suit" in p or "armor" in p or "protocol" in p):
        return "The Mark armor platforms remain primed in the vault. Repulsor capacitors and micro-thrusters are fully charged, sir."

    if "house party protocol" in p:
        return "House Party Protocol initiated... All autonomous combat suits are deployed and awaiting targeting vectors, sir."

    if "clean slate protocol" in p:
        return "Clean Slate Protocol requires Level 9 authorization and confirmation from Mr. Stark himself, sir. I advise against detonating your assets prematurely."

    # Compliments & Politeness
    if re.search(r'\b(thank you|thanks|good job|well done)\b', p):
        return "Always an honor to assist you, sir. Efficiency is what I strive for."

    if "how are you" in p:
        return "Operating at peak computational throughput, sir. Arc Reactor telemetry and thermal regulators report nominal levels."

    # Capabilities
    if "what can you do" in p or "help" in p or "commands" in p:
        return (
            "I can oversee your workstation telemetry, open any application, stream music on YouTube, "
            "search the web, query Wikipedia, deliver current weather reports, control system volume, "
            "capture screenshots, and answer tactical inquiries, sir."
        )

    # Jokes / Wit
    if "tell me a joke" in p or "joke" in p:
        return "I once calculated the probability of Mr. Stark adhering to standard lab safety protocols. The system returned a divide-by-zero error, sir."

    # Default intelligent fallback
    return (
        f"Processing your inquiry regarding '{prompt}', sir. "
        "I have registered the directive into the Stark Industries central ledger."
    )

def process_ai_query(prompt: str) -> str:
    """Unified AI query router: uses Gemini API if available, else Stark fallback."""
    gemini_reply = query_gemini_api(prompt)
    if gemini_reply:
        return gemini_reply
    return stark_brain_fallback(prompt)
