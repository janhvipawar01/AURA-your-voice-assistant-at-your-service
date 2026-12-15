"""Command routing for AURA.

AURA uses simple, transparent keyword matching: the first rule whose pattern
appears in the spoken command decides which skill runs. Order matters, so more
specific rules come first.
"""
import datetime
import re

from . import skills

EXIT_PATTERN = r"\b(bye|goodbye|good bye|stop|exit|quit)\b"

# (regex pattern, skill) - checked in order
RULES = [
    (r"\bcan you\b|\bwhat can you do\b", skills.can_you),
    (r"\bopen youtube\b", skills.open_youtube),
    (r"\bcovid\b|\bcorona\b", skills.covid),
    (r"\bopen google\b", skills.open_google),
    (r"\bopen (gmail|google mail|mail)\b", skills.open_gmail),
    (r"\bweather\b", skills.weather),
    (r"\bplay\b", skills.play_song),
    (r"\bcamera\b|\btake a (photo|picture|pic)\b", skills.take_photo),
    (r"\bscreenshot\b", skills.take_screenshot),
    (r"\btime\b", skills.tell_time),
    (r"\bnews\b", skills.news),
    (r"\bwikipedia\b|\btell me about\b", skills.wikipedia_search),
    (r"\bsearch\b", skills.search_web),
    (r"\bjoke\b|\bmake me laugh\b", skills.tell_joke),
]


class Assistant:
    """Ties an I/O back-end to the skills."""

    def __init__(self, io, name: str = "aura"):
        self.io = io
        self.name = name

    def greet(self) -> None:
        self.io.say(skills.greeting(datetime.datetime.now().hour))
        self.io.say("I am AURA. How can I help you?")

    def handle(self, command: str) -> bool:
        """Run the skill for ``command``. Returns False when AURA should exit."""
        command = command.lower().strip()
        if not command:
            return True
        if re.search(EXIT_PATTERN, command):
            self.io.say("Your personal assistant AURA is shutting down. Goodbye")
            return False
        for pattern, skill in RULES:
            if re.search(pattern, command):
                skill(command, self.io)
                return True
        self.io.say("Sorry, I did not understand that. Please say it again.")
        return True

    def run(self) -> None:
        self.greet()
        while True:
            command = self.io.listen()
            if not command:
                continue
            if not self.handle(command):
                break
