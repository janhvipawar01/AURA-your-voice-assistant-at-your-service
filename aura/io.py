"""Input/output back-ends for AURA.

VoiceIO  - microphone in, speech out (the real assistant).
TextIO   - keyboard in, text out (no microphone or speakers needed; handy for
           development, testing and machines without audio hardware).

Audio libraries are imported lazily so the rest of the package can be used and
tested without them installed.
"""


class TextIO:
    """Keyboard / console interface."""

    def say(self, text: str) -> None:
        print(f"AURA: {text}")

    def listen(self) -> str:
        try:
            return input("You: ").strip().lower()
        except EOFError:
            return "bye"


class VoiceIO:
    """Microphone + text-to-speech interface."""

    def __init__(self, language: str = "en-in", voice_index: int = 1):
        import pyttsx3
        import speech_recognition as sr

        self._sr = sr
        self.language = language
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty("voices")
        # The original project used the second installed voice (female on Windows).
        if voices:
            self.engine.setProperty("voice", voices[min(voice_index, len(voices) - 1)].id)

    def say(self, text: str) -> None:
        print(f"AURA: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self) -> str:
        """Listen once and return the recognised text in lower case ('' on failure)."""
        sr = self._sr
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Listening...")
            audio = self.recognizer.listen(source)
        try:
            text = self.recognizer.recognize_google(audio, language=self.language)
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            self.say("I could not reach the speech service. Please check your internet connection.")
            return ""
        print(f"You: {text}")
        return text.lower()
