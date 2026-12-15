"""AURA skills: one function per thing the assistant can do.

Every skill has the signature ``skill(command: str, io) -> None`` where ``io``
provides ``say(text)`` and ``listen()``. Third-party libraries are imported
inside the skill that needs them, so a missing optional package only disables
that one feature.
"""
import datetime
import os
import re
import webbrowser
from pathlib import Path
from urllib.parse import quote_plus

import requests

CAPTURE_DIR = Path("captures")
WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
COVID_URL = "https://disease.sh/v3/covid-19/all"
NEWS_URL = "https://timesofindia.indiatimes.com/home/headlines"

CAPABILITIES = (
    "I can play songs, tell you the time, the weather, covid counts and the news, "
    "search the web and Wikipedia, open Google, Gmail and YouTube, take photos and "
    "screenshots, and tell jokes."
)


# ------------------------------------------------------------------ helpers
def greeting(hour: int) -> str:
    """Time-of-day greeting."""
    if 0 <= hour < 12:
        return "Hello, Good Morning"
    if 12 <= hour < 18:
        return "Hello, Good Afternoon"
    return "Hello, Good Evening"


def strip_words(command: str, *words: str) -> str:
    """Remove filler words from a command and tidy the whitespace."""
    for word in words:
        command = re.sub(rf"\b{re.escape(word)}\b", " ", command)
    return " ".join(command.split())


def _stamp() -> str:
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")


def _open(io, url: str, message: str) -> None:
    webbrowser.open_new_tab(url)
    io.say(message)


# ------------------------------------------------------------------- skills
def can_you(command, io):
    io.say(CAPABILITIES)


def open_youtube(command, io):
    _open(io, "https://www.youtube.com", "YouTube is open now")


def open_google(command, io):
    _open(io, "https://www.google.com", "Google is opening now")


def open_gmail(command, io):
    _open(io, "https://mail.google.com", "Gmail is opening now")


def tell_time(command, io):
    io.say("The time is " + datetime.datetime.now().strftime("%I:%M %p"))


def news(command, io):
    _open(io, NEWS_URL, "Here are some headlines from the Times of India. Happy reading")


def search_web(command, io):
    query = strip_words(command, "search", "for", "aura")
    if not query:
        io.say("What should I search for?")
        return
    _open(io, "https://www.google.com/search?q=" + quote_plus(query), "Searching " + query)


def play_song(command, io):
    song = strip_words(command, "play", "aura")
    if not song:
        io.say("What would you like me to play?")
        return
    io.say("Playing " + song)
    try:
        import pywhatkit
        pywhatkit.playonyt(song)
    except Exception as exc:  # no internet, missing package, ...
        io.say("Sorry, I could not play that. " + type(exc).__name__)


def wikipedia_search(command, io):
    topic = strip_words(command, "tell me about", "tell me", "using", "on", "wikipedia", "aura")
    if not topic:
        io.say("What should I look up on Wikipedia?")
        return
    io.say("Searching Wikipedia")
    try:
        import wikipedia
        summary = wikipedia.summary(topic, sentences=3)
    except Exception:
        io.say("Sorry, I could not find anything on Wikipedia for " + topic)
        return
    io.say("According to Wikipedia, " + summary)


def tell_joke(command, io):
    try:
        import pyjokes
        io.say(pyjokes.get_joke())
    except Exception:
        io.say("I forgot my best joke. Ask me again later.")


def weather(command, io):
    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        io.say("The weather service is not set up. Please set the OPENWEATHER API KEY variable.")
        return
    io.say("What is the city name?")
    city = io.listen()
    if not city:
        io.say("I did not catch the city name.")
        return
    try:
        response = requests.get(
            WEATHER_URL,
            params={"q": city, "appid": api_key, "units": "metric"},
            timeout=10,
        )
        data = response.json()
    except (requests.RequestException, ValueError):
        io.say("Sorry, I could not get the weather right now.")
        return
    if str(data.get("cod")) != "200":
        io.say("City not found")
        return
    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    description = data["weather"][0]["description"]
    io.say(f"In {city}, it is {temp:.1f} degrees Celsius with {description}. "
           f"Humidity is {humidity} percent.")


def covid(command, io):
    try:
        data = requests.get(COVID_URL, timeout=10).json()
        io.say(
            f"Total confirmed cases: {data['cases']:,}. "
            f"Total active cases: {data['active']:,}. "
            f"Total recovered: {data['recovered']:,}. "
            f"Total deaths: {data['deaths']:,}."
        )
    except (requests.RequestException, ValueError, KeyError):
        io.say("Sorry, I could not fetch the covid numbers right now.")


def take_photo(command, io):
    CAPTURE_DIR.mkdir(exist_ok=True)
    path = CAPTURE_DIR / f"photo_{_stamp()}.jpg"
    try:
        from ecapture import ecapture as ec
        ec.capture(0, False, str(path))
    except Exception:
        io.say("Sorry, I could not use the camera.")
        return
    io.say(f"Smile please, photo taken and saved as {path.name}")


def take_screenshot(command, io):
    CAPTURE_DIR.mkdir(exist_ok=True)
    path = CAPTURE_DIR / f"screenshot_{_stamp()}.png"
    try:
        import pyscreenshot as ImageGrab
        ImageGrab.grab().save(path)
    except Exception:
        io.say("Sorry, I could not take a screenshot.")
        return
    io.say(f"Screenshot taken and saved as {path.name}")
