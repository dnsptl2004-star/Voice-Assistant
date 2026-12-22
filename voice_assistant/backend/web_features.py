"""
Web-ready features for the Voice Assistant backend.
Provides calculator, unit conversion, time/date, live weather, Wikipedia summaries,
jokes/quotes/facts, timers, notes, and web URL resolution.
"""

import ast
import math
import operator
import random
import re
from datetime import datetime
from urllib.parse import quote_plus
import requests

# Safe AST operators for calculator
_SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _eval_ast(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_OPERATORS:
        return _SAFE_OPERATORS[type(node.op)](_eval_ast(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPERATORS:
        left = _eval_ast(node.left)
        right = _eval_ast(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent too large")
        return _SAFE_OPERATORS[type(node.op)](left, right)
    raise ValueError("Unsupported expression")


def try_calculator(text: str):
    """Evaluate natural-language or symbolic math expressions safely."""
    lower = text.lower().strip()

    # Percentage: "what is 15% of 240" or "15 percent of 240"
    pct_match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:%|percent)\s+of\s+(\d+(?:\.\d+)?)", lower
    )
    if pct_match:
        pct = float(pct_match.group(1))
        base = float(pct_match.group(2))
        val = (pct / 100.0) * base
        formatted = int(val) if val.is_integer() else round(val, 4)
        return {
            "intent": "calculator",
            "response": f"{pct:g}% of {base:g} is {formatted}.",
            "parameters": {"expression": f"{pct}% of {base}", "result": formatted},
            "web_action": {"type": "calculator", "expression": f"{pct}% of {base}", "result": str(formatted)},
        }

    # Square root: "square root of 144"
    sqrt_match = re.search(r"(?:square root|sqrt)\s+(?:of\s+)?(\d+(?:\.\d+)?)", lower)
    if sqrt_match:
        num = float(sqrt_match.group(1))
        val = math.sqrt(num)
        formatted = int(val) if val.is_integer() else round(val, 4)
        return {
            "intent": "calculator",
            "response": f"The square root of {num:g} is {formatted}.",
            "parameters": {"expression": f"sqrt({num:g})", "result": formatted},
            "web_action": {"type": "calculator", "expression": f"√{num:g}", "result": str(formatted)},
        }

    # General math expression
    is_calc_trigger = any(
        lower.startswith(p) for p in ("calculate ", "compute ", "what is ", "what's ", "eval ", "math ")
    )
    expr = lower
    for prefix in ("calculate ", "compute ", "what is ", "what's ", "eval ", "math "):
        if expr.startswith(prefix):
            expr = expr[len(prefix):]
            break

    expr = (
        expr.replace("plus", "+")
        .replace("minus", "-")
        .replace("times", "*")
        .replace("multiplied by", "*")
        .replace("divided by", "/")
        .replace("to the power of", "**")
        .replace("^", "**")
        .replace("x", "*")
        .strip(" ?.")
    )

    if not re.fullmatch(r"[\d\s\+\-\*/\(\)\.%]+", expr):
        return None
    if not any(op in expr for op in ("+", "-", "*", "/", "%")) and not is_calc_trigger:
        return None

    try:
        tree = ast.parse(expr, mode="eval")
        val = _eval_ast(tree.body)
        formatted = int(val) if isinstance(val, float) and val.is_integer() else round(val, 4)
        return {
            "intent": "calculator",
            "response": f"The answer is {formatted}.",
            "parameters": {"expression": expr, "result": formatted},
            "web_action": {"type": "calculator", "expression": expr, "result": str(formatted)},
        }
    except Exception:
        return None


def try_unit_conversion(text: str):
    """Convert common units (length, weight, temperature)."""
    lower = text.lower().strip()
    m = re.search(
        r"(?:convert\s+)?(-?\d+(?:\.\d+)?)\s*"
        r"(km|kilometers?|miles?|mi|m|meters?|ft|feet|cm|inches?|in|kg|kilograms?|lbs?|pounds?|c|celsius|f|fahrenheit)"
        r"\s+(?:to|in)\s+"
        r"(km|kilometers?|miles?|mi|m|meters?|ft|feet|cm|inches?|in|kg|kilograms?|lbs?|pounds?|c|celsius|f|fahrenheit)",
        lower,
    )
    if not m:
        return None

    val = float(m.group(1))
    src = m.group(2).rstrip("s")
    dst = m.group(3).rstrip("s")

    alias = {
        "kilometer": "km", "mile": "mi", "meter": "m", "foot": "ft", "feet": "ft",
        "inche": "in", "inch": "in", "kilogram": "kg", "pound": "lb", "lbs": "lb",
        "celsiu": "c", "fahrenheit": "f",
    }
    src = alias.get(src, src)
    dst = alias.get(dst, dst)

    result = None
    if src == "c" and dst == "f":
        result = (val * 9 / 5) + 32
    elif src == "f" and dst == "c":
        result = (val - 32) * 5 / 9
    else:
        to_meters = {"km": 1000.0, "mi": 1609.344, "m": 1.0, "ft": 0.3048, "cm": 0.01, "in": 0.0254}
        to_kg = {"kg": 1.0, "lb": 0.45359237}
        if src in to_meters and dst in to_meters:
            result = val * to_meters[src] / to_meters[dst]
        elif src in to_kg and dst in to_kg:
            result = val * to_kg[src] / to_kg[dst]

    if result is None:
        return None

    formatted = round(result, 2)
    return {
        "intent": "unit_conversion",
        "response": f"{val:g} {src} is {formatted} {dst}.",
        "parameters": {"value": val, "from": src, "to": dst, "result": formatted},
        "web_action": {"type": "calculator", "expression": f"{val:g} {src} → {dst}", "result": f"{formatted} {dst}"},
    }


def try_time_date(text: str):
    """Handle time and date queries."""
    lower = text.lower().strip()
    now = datetime.now()
    if any(p in lower for p in ("what time", "current time", "tell me the time", "time is it")):
        t = now.strftime("%I:%M %p").lstrip("0")
        return {
            "intent": "time_date",
            "response": f"It's currently {t}.",
            "parameters": {"time": t},
        }
    if any(p in lower for p in ("what date", "today's date", "todays date", "what day is it", "what's the date")):
        d = now.strftime("%A, %B %d, %Y")
        return {
            "intent": "time_date",
            "response": f"Today is {d}.",
            "parameters": {"date": d},
        }
    return None


def try_timer(text: str):
    """Parse timer commands like 'set a timer for 5 minutes'."""
    lower = text.lower().strip()
    if "timer" not in lower:
        return None

    total_seconds = 0
    for amount, unit in re.findall(r"(\d+)\s*(hour|hr|hrs|hours|minute|min|mins|minutes|second|sec|secs|seconds)", lower):
        n = int(amount)
        if unit.startswith(("h",)):
            total_seconds += n * 3600
        elif unit.startswith(("m",)):
            total_seconds += n * 60
        else:
            total_seconds += n

    if total_seconds <= 0:
        return {
            "intent": "set_timer",
            "response": "Please specify a duration, like 'set a timer for 5 minutes'.",
            "parameters": {},
        }

    mins, secs = divmod(total_seconds, 60)
    hrs, mins = divmod(mins, 60)
    parts = []
    if hrs:
        parts.append(f"{hrs} hour{'s' if hrs > 1 else ''}")
    if mins:
        parts.append(f"{mins} minute{'s' if mins > 1 else ''}")
    if secs:
        parts.append(f"{secs} second{'s' if secs > 1 else ''}")
    label = " ".join(parts)

    return {
        "intent": "set_timer",
        "response": f"Starting a timer for {label}.",
        "parameters": {"seconds": total_seconds, "label": label},
        "web_action": {"type": "start_timer", "seconds": total_seconds, "label": label},
    }


def try_note(text: str):
    """Parse note / to-do commands."""
    lower = text.lower().strip()
    prefixes = (
        "take a note ", "note down ", "save note ", "add a note ",
        "add to my list ", "add to list ", "remind me to ", "remember to ",
    )
    for prefix in prefixes:
        if lower.startswith(prefix):
            note_text = text[len(prefix):].strip()
            if note_text:
                return {
                    "intent": "add_note",
                    "response": f"Saved to your notes: {note_text}",
                    "parameters": {"text": note_text},
                    "web_action": {"type": "add_note", "text": note_text},
                }
    return None


def try_weather(text: str):
    """Fetch live weather using Open-Meteo (free, no API key)."""
    lower = text.lower().strip()
    if "weather" not in lower and "temperature in" not in lower:
        return None

    m = re.search(r"(?:weather|temperature)\s+(?:in|for|at)\s+([a-zA-Z\s,]+)", lower)
    city = m.group(1).strip(" ?.") if m else "New Delhi"

    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=3,
        ).json()
        results = geo.get("results") or []
        if not results:
            return {
                "intent": "weather",
                "response": f"I couldn't find weather data for {city}.",
                "parameters": {"city": city},
            }
        place = results[0]
        lat, lon = place["latitude"], place["longitude"]
        resolved_name = f"{place['name']}, {place.get('country', '')}".strip(", ")

        w = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            },
            timeout=3,
        ).json()
        cur = w.get("current", {})
        temp_c = cur.get("temperature_2m")
        humidity = cur.get("relative_humidity_2m")
        wind = cur.get("wind_speed_10m")

        return {
            "intent": "weather",
            "response": f"In {resolved_name}, it's currently {temp_c}°C with {humidity}% humidity and wind at {wind} km/h.",
            "parameters": {"city": resolved_name, "temp_c": temp_c, "humidity": humidity, "wind_kph": wind},
            "web_action": {
                "type": "weather",
                "city": resolved_name,
                "temp_c": temp_c,
                "humidity": humidity,
                "wind_kph": wind,
            },
        }
    except Exception:
        return {
            "intent": "weather",
            "response": f"Weather service is temporarily unreachable for {city}.",
            "parameters": {"city": city},
        }


def try_wikipedia(text: str):
    """Fetch a concise Wikipedia summary for 'tell me about X' or 'who is X'."""
    lower = text.lower().strip()
    m = re.match(r"^(?:tell me about|who is|what is|wikipedia)\s+(.+)$", lower)
    if not m:
        return None
    topic = m.group(1).strip(" ?.")
    if not topic or len(topic) < 2:
        return None

    try:
        resp = requests.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote_plus(topic.replace(' ', '_'))}",
            headers={"User-Agent": "VoiceAssistant/1.0"},
            timeout=3,
        )
        if resp.status_code != 200:
            return None
        data = resp.json()
        extract = (data.get("extract") or "").strip()
        if not extract:
            return None
        # Keep first 2 sentences for crisp TTS
        sentences = re.split(r"(?<=[.!?])\s+", extract)
        short = " ".join(sentences[:2])
        url = data.get("content_urls", {}).get("desktop", {}).get("page", "")
        title = data.get("title", topic)
        return {
            "intent": "wikipedia",
            "response": short,
            "parameters": {"title": title, "url": url},
            "web_action": {"type": "wiki", "title": title, "summary": short, "url": url},
        }
    except Exception:
        return None


_JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the developer go broke? Because they used up all their cache.",
    "There are 10 types of people in the world: those who understand binary, and those who don't.",
    "A SQL query walks into a bar, walks up to two tables and asks: 'Can I join you?'",
]

_QUOTES = [
    "The best way to predict the future is to invent it. — Alan Kay",
    "Simplicity is the ultimate sophistication. — Leonardo da Vinci",
    "First, solve the problem. Then, write the code. — John Johnson",
    "Stay hungry, stay foolish. — Steve Jobs",
]

_FACTS = [
    "Honey never spoils. Archaeologists have found 3,000-year-old honey in Egyptian tombs that is still edible.",
    "Octopuses have three hearts and blue blood.",
    "A day on Venus is longer than a year on Venus.",
    "The first computer bug was an actual moth found in a Harvard Mark II computer in 1947.",
]


def try_entertainment(text: str):
    """Return a joke, motivational quote, or fun fact."""
    lower = text.lower().strip()
    if "joke" in lower:
        return {"intent": "entertainment", "response": random.choice(_JOKES), "parameters": {"kind": "joke"}}
    if "quote" in lower or "motivate" in lower:
        return {"intent": "entertainment", "response": random.choice(_QUOTES), "parameters": {"kind": "quote"}}
    if "fun fact" in lower or "fact" in lower:
        return {"intent": "entertainment", "response": random.choice(_FACTS), "parameters": {"kind": "fact"}}
    return None


def process_web_feature(text: str):
    """Run all web-ready feature matchers in priority order."""
    for handler in (
        try_timer,
        try_note,
        try_time_date,
        try_unit_conversion,
        try_calculator,
        try_weather,
        try_entertainment,
        try_wikipedia,
    ):
        res = handler(text)
        if res is not None:
            return res
    return None


# Multi-language (Hindi & Gujarati) command normalization for physical laptop & web actions
_MULTILANG_PHRASE_MAP = {
    # Hindi physical laptop & web commands
    "यूट्यूब खोलो": "open youtube",
    "क्रोम खोलो": "open chrome",
    "नोटपैड खोलो": "open notepad",
    "कैलकुलेटर खोलो": "open calculator",
    "फाइल एक्सप्लोरर खोलो": "open file explorer",
    "आवाज़ बढ़ाओ": "increase volume",
    "वॉल्यूम बढ़ाओ": "increase volume",
    "आवाज़ कम करो": "decrease volume",
    "वॉल्यूम कम करो": "decrease volume",
    "म्यूट करो": "mute volume",
    "ब्राइटनेस बढ़ाओ": "increase brightness",
    "ब्राइटनेस कम करो": "decrease brightness",
    "स्क्रीनशॉट लो": "take screenshot",
    "लैपटॉप लॉक करो": "lock",
    "स्लीप मोड": "sleep",
    "समय क्या हुआ है": "what time is it",
    "आज की तारीख": "what is today's date",
    "मौसम": "weather",
    "जोक सुनाओ": "tell me a joke",
    # Gujarati physical laptop & web commands
    "યુટ્યુબ ખોલો": "open youtube",
    "ક્રોમ ખોલો": "open chrome",
    "નોટપેડ ખોલો": "open notepad",
    "કેલ્ક્યુલેટર ખોલો": "open calculator",
    "ફાઇલ એક્સપ્લોરર ખોલો": "open file explorer",
    "વોલ્યુમ વધારો": "increase volume",
    "અવાજ વધારો": "increase volume",
    "વોલ્યુમ ઘટાડો": "decrease volume",
    "અવાજ ઘટાડો": "decrease volume",
    "મ્યૂટ કરો": "mute volume",
    "બ્રાઇટનેસ વધારો": "increase brightness",
    "બ્રાઇટનેસ ઘટાડો": "decrease brightness",
    "સ્ક્રીનશોટ લો": "take screenshot",
    "લેપટોપ લોક કરો": "lock",
    "સ્લીપ મોડ": "sleep",
    "સમય શું થયો": "what time is it",
    "આજની તારીખ": "what is today's date",
    "હવામાન": "weather",
    "જોક સંભળાવો": "tell me a joke",
}


def normalize_multilang_command(text: str) -> str:
    """Normalize Hindi and Gujarati commands into English intents for local & web execution."""
    cleaned = text.strip()
    if cleaned in _MULTILANG_PHRASE_MAP:
        return _MULTILANG_PHRASE_MAP[cleaned]

    # Prefix/keyword matching for open/search in Hindi & Gujarati
    for suffix in (" ખોલો", " खोलो"):
        if cleaned.endswith(suffix):
            target = cleaned[:-len(suffix)].strip()
            return f"open {target}"

    for suffix in (" બંધ કરો", " बंद करो"):
        if cleaned.endswith(suffix):
            target = cleaned[:-len(suffix)].strip()
            return f"close {target}"

    for prefix in ("सर्च करो ", "ખોજો ", "શોધો "):
        if cleaned.startswith(prefix):
            query = cleaned[len(prefix):].strip()
            return f"search for {query}"

    return cleaned


def try_free_web_answer(text: str):
    """Free zero-key fallback using DuckDuckGo Instant Answer + Wikipedia."""
    query = (text or "").strip()
    if not query:
        return None
    try:
        ddg = requests.get(
            "https://api.duckduckgo.com/",
            params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
            timeout=3,
        ).json()
        abstract = (ddg.get("AbstractText") or ddg.get("Answer") or "").strip()
        if abstract:
            return abstract
    except Exception:
        pass

    wiki = try_wikipedia(f"tell me about {query}")
    if wiki and wiki.get("response"):
        return wiki["response"]
    return None
