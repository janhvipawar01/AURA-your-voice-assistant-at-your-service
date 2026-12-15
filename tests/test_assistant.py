"""Unit tests. They need no microphone, speakers or internet connection."""
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aura import skills
from aura.assistant import Assistant


class FakeIO:
    def __init__(self, replies=()):
        self.said, self.replies = [], list(replies)

    def say(self, text):
        self.said.append(text)

    def listen(self):
        return self.replies.pop(0) if self.replies else ""


def fake_module(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    return mock.patch.dict(sys.modules, {name: module})


class GreetingTests(unittest.TestCase):
    def test_greetings(self):
        self.assertEqual(skills.greeting(8), "Hello, Good Morning")
        self.assertEqual(skills.greeting(12), "Hello, Good Afternoon")
        self.assertEqual(skills.greeting(17), "Hello, Good Afternoon")
        self.assertEqual(skills.greeting(18), "Hello, Good Evening")
        self.assertEqual(skills.greeting(0), "Hello, Good Morning")


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.io = FakeIO()
        self.aura = Assistant(self.io)

    def test_exit_words(self):
        for word in ("bye", "good bye", "goodbye", "stop"):
            self.assertFalse(Assistant(FakeIO()).handle(word), word)

    def test_empty_command_is_ignored(self):
        self.assertTrue(self.aura.handle("   "))
        self.assertEqual(self.io.said, [])

    def test_unknown_command(self):
        self.assertTrue(self.aura.handle("blah blah"))
        self.assertIn("did not understand", self.io.said[-1])

    def test_capabilities(self):
        self.aura.handle("what can you do aura")
        self.assertIn("play songs", self.io.said[-1])

    def test_time(self):
        self.aura.handle("what is the time")
        self.assertTrue(self.io.said[-1].startswith("The time is "))

    def test_word_boundaries(self):
        # 'display' contains 'play' but must not trigger the song skill
        self.aura.handle("display settings")
        self.assertIn("did not understand", self.io.said[-1])

    def test_open_sites(self):
        cases = {
            "open youtube": "https://www.youtube.com",
            "open google": "https://www.google.com",
            "open gmail": "https://mail.google.com",
            "tell me news": skills.NEWS_URL,
        }
        for command, url in cases.items():
            with mock.patch("webbrowser.open_new_tab") as opener:
                self.aura.handle(command)
                opener.assert_called_once_with(url)

    def test_search_encodes_query(self):
        with mock.patch("webbrowser.open_new_tab") as opener:
            self.aura.handle("search butterfly images")
        opener.assert_called_once_with("https://www.google.com/search?q=butterfly+images")


class SkillTests(unittest.TestCase):
    def test_play_song(self):
        io, played = FakeIO(), []
        with fake_module("pywhatkit", playonyt=played.append):
            Assistant(io).handle("play dynamite by bts")
        self.assertEqual(played, ["dynamite by bts"])
        self.assertEqual(io.said[-1], "Playing dynamite by bts")

    def test_wikipedia_topic_is_cleaned(self):
        io, seen = FakeIO(), {}

        def summary(topic, sentences):
            seen.update(topic=topic, sentences=sentences)
            return "A boy band."

        with fake_module("wikipedia", summary=summary):
            Assistant(io).handle("tell me about bts boy band using wikipedia")
        self.assertEqual(seen, {"topic": "bts boy band", "sentences": 3})
        self.assertIn("According to Wikipedia", io.said[-1])

    def test_wikipedia_failure(self):
        def boom(*args, **kwargs):
            raise RuntimeError("no page")

        io = FakeIO()
        with fake_module("wikipedia", summary=boom):
            Assistant(io).handle("wikipedia python")
        self.assertIn("could not find", io.said[-1])

    def test_joke(self):
        io = FakeIO()
        with fake_module("pyjokes", get_joke=lambda: "A joke"):
            Assistant(io).handle("make me laugh")
        self.assertEqual(io.said[-1], "A joke")

    def test_weather_success(self):
        payload = {"cod": 200, "main": {"temp": 31.4, "humidity": 33},
                   "weather": [{"description": "smoke"}]}
        io = FakeIO(replies=["navi mumbai"])
        with mock.patch.dict(os.environ, {"OPENWEATHER_API_KEY": "test"}), \
                mock.patch("requests.get") as get:
            get.return_value.json.return_value = payload
            Assistant(io).handle("how is the weather today")
        self.assertIn("31.4 degrees Celsius", io.said[-1])
        self.assertEqual(get.call_args.kwargs["params"]["units"], "metric")

    def test_weather_city_not_found(self):
        io = FakeIO(replies=["nowhere"])
        with mock.patch.dict(os.environ, {"OPENWEATHER_API_KEY": "test"}), \
                mock.patch("requests.get") as get:
            get.return_value.json.return_value = {"cod": "404"}
            Assistant(io).handle("weather")
        self.assertEqual(io.said[-1], "City not found")

    def test_weather_without_api_key(self):
        io = FakeIO()
        with mock.patch.dict(os.environ, {}, clear=True):
            Assistant(io).handle("weather")
        self.assertIn("not set up", io.said[-1])

    def test_covid(self):
        io = FakeIO()
        data = {"cases": 1000, "active": 200, "recovered": 700, "deaths": 100}
        with mock.patch("requests.get") as get:
            get.return_value.json.return_value = data
            Assistant(io).handle("covid related information")
        self.assertIn("Total confirmed cases: 1,000", io.said[-1])

    def test_screenshot(self):
        saved = []
        fake_image = mock.Mock()
        fake_image.save = lambda path: saved.append(str(path))
        io = FakeIO()
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(skills, "CAPTURE_DIR", Path(tmp)), \
                fake_module("pyscreenshot", grab=lambda: fake_image):
            Assistant(io).handle("take a screenshot")
        self.assertTrue(saved and saved[0].endswith(".png"))
        self.assertIn("Screenshot taken", io.said[-1])

    def test_photo(self):
        captured = []
        ecapture_pkg = types.ModuleType("ecapture")
        ecapture_pkg.ecapture = types.SimpleNamespace(
            capture=lambda cam, window, path: captured.append(path))
        io = FakeIO()
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(skills, "CAPTURE_DIR", Path(tmp)), \
                mock.patch.dict(sys.modules, {"ecapture": ecapture_pkg}):
            Assistant(io).handle("take a photo")
        self.assertTrue(captured and captured[0].endswith(".jpg"))
        self.assertIn("photo taken", io.said[-1])


if __name__ == "__main__":
    unittest.main()
