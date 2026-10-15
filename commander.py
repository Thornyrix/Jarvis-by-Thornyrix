import re
import datetime
import system_control
import services

def parse_and_execute(command: str) -> dict:
    """
    Parse natural language commands and execute the corresponding action.
    Returns a dict with:
      - response_text: str (the text to speak and display)
      - action_type: str (e.g., 'telemetry', 'screenshot', 'app', 'media', 'general')
      - payload: dict (optional extra data, e.g., image url, metrics)
    """
    cmd = command.strip().lower()
    # Strip leading "jarvis" or punctuation
    cmd_clean = re.sub(r'^(jarvis|hey jarvis|ok jarvis|please|could you|can you)\s*', '', cmd).strip()
    cmd_clean = re.sub(r'[?!.,]+$', '', cmd_clean).strip()

    if not cmd_clean:
        return {
            "response_text": "At your service, sir. How may I assist you?",
            "action_type": "greeting",
            "payload": {}
        }

    # 1. System Diagnostics / Telemetry
    if re.search(r'\b(system status|diagnostics|telemetry|pc status|system report|health check)\b', cmd_clean):
        t = system_control.get_system_telemetry()
        verbal = (
            f"Diagnostics indicate CPU utilization is at {t['cpu_percent']} percent. "
            f"Memory allocation is at {t['ram_percent']} percent, with {t['ram_used_gb']} gigabytes active. "
            f"Power cell is at {t['battery_percent']} percent. Workstation uptime is {t['uptime']}. "
            "All subroutines are performing within nominal parameters, sir."
        )
        return {
            "response_text": verbal,
            "action_type": "telemetry",
            "payload": t
        }

    # 2. Time & Date
    if re.search(r'\b(what time is it|tell me the time|current time|the time)\b', cmd_clean):
        now = datetime.datetime.now()
        time_str = now.strftime("%I:%M %p")
        return {
            "response_text": f"The current time is {time_str}, sir.",
            "action_type": "time",
            "payload": {"time": time_str}
        }

    if re.search(r'\b(what is today\'s date|what\'s the date|current date|today\'s date)\b', cmd_clean):
        now = datetime.datetime.now()
        date_str = now.strftime("%A, %B %d, %Y")
        return {
            "response_text": f"Today is {date_str}, sir.",
            "action_type": "date",
            "payload": {"date": date_str}
        }

    # 3. Screenshot
    if "screenshot" in cmd_clean or "capture screen" in cmd_clean or "snap screen" in cmd_clean:
        msg, img_url = system_control.take_screenshot()
        return {
            "response_text": msg,
            "action_type": "screenshot",
            "payload": {"image_url": img_url}
        }

    # 4. Lock workstation
    if re.search(r'\b(lock pc|lock computer|lock screen|lock workstation)\b', cmd_clean):
        msg = system_control.lock_workstation()
        return {
            "response_text": msg,
            "action_type": "security",
            "payload": {}
        }

    # 5. Volume controls
    if any(w in cmd_clean for w in ["mute", "unmute", "volume up", "volume down", "raise volume", "lower volume"]):
        msg = system_control.control_volume(cmd_clean)
        return {
            "response_text": msg,
            "action_type": "volume",
            "payload": {}
        }

    # 6. Weather
    weather_match = re.search(r'(?:weather in|weather for|temperature in|forecast for)\s+([a-zA-Z\s]+)', cmd_clean)
    if weather_match:
        city = weather_match.group(1).strip()
        msg = services.get_weather(city)
        return {
            "response_text": msg,
            "action_type": "weather",
            "payload": {"location": city}
        }
    elif "weather" in cmd_clean or "temperature" in cmd_clean:
        msg = services.get_weather("London")  # default iconic Stark headquarters or London
        return {
            "response_text": msg,
            "action_type": "weather",
            "payload": {"location": "London"}
        }

    # 7. Media & Music (YouTube)
    play_match = re.search(r'^(?:play|stream|listen to)\s+(.+)', cmd_clean)
    if play_match and not cmd_clean.startswith("play game"):
        query = play_match.group(1).strip()
        msg = services.play_youtube(query)
        return {
            "response_text": msg,
            "action_type": "media",
            "payload": {"query": query}
        }

    # 8. Web Search (Google)
    search_match = re.search(r'^(?:search google for|google|search for|look up|search)\s+(.+)', cmd_clean)
    if search_match:
        query = search_match.group(1).strip()
        msg = services.search_web(query)
        return {
            "response_text": msg,
            "action_type": "search",
            "payload": {"query": query}
        }

    # 9. App Launcher
    app_match = re.search(r'^(?:open|launch|start)\s+(.+)', cmd_clean)
    if app_match:
        app_target = app_match.group(1).strip()
        # If user says "open youtube", handle as web
        if "youtube" in app_target:
            return {
                "response_text": "Opening YouTube interface, sir.",
                "action_type": "media",
                "payload": {"query": "home"}
            }
        msg = system_control.open_application(app_target)
        return {
            "response_text": msg,
            "action_type": "application",
            "payload": {"app": app_target}
        }

    # 10. Wikipedia lookup
    wiki_match = re.search(r'^(?:wikipedia|tell me about|who was|who is|what is a|what is an|what is)\s+(.+)', cmd_clean)
    if wiki_match:
        topic = wiki_match.group(1).strip()
        # Don't hijack questions like "who are you"
        if not re.search(r'\b(you|jarvis|your name)\b', topic):
            msg = services.get_wikipedia_summary(topic)
            if "historical records" in msg:
                return {
                    "response_text": msg,
                    "action_type": "knowledge",
                    "payload": {"topic": topic}
                }

    # 11. Conversational / AI Query (Gemini or Stark Fallback)
    reply = services.process_ai_query(command)
    return {
        "response_text": reply,
        "action_type": "ai_conversation",
        "payload": {}
    }
