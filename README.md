# 🎙️ AuraVox

### AURA: your Python voice assistant, at your service

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Speech](https://img.shields.io/badge/Speech-SpeechRecognition%20%2B%20pyttsx3-orange)
![Tests](https://img.shields.io/badge/Tests-19%20passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

**AuraVox** is the home of **AURA**, a desktop voice assistant written in Python. Speak to it and it answers out loud. It can play songs, tell you the time, weather, news and COVID-19 numbers, search Google and Wikipedia, open websites, take photos and screenshots, and tell jokes.

AURA draws its inspiration from assistants like Google Assistant, Cortana and Siri. It started as a B.E. mini project at Terna Engineering College (University of Mumbai, 2020-21) and led to the paper *"AURA - Your Virtual Assistant, at Your Service"* (ICCIML 2022, Springer).

---

## Features

| Say something like... | AURA will... |
|---|---|
| *"what can you do"* | list what it can do |
| *"what is the time"* | tell you the current time |
| *"how is the weather today"* | ask for a city, then give the temperature (°C), humidity and conditions |
| *"covid related information"* | read out total confirmed, active, recovered cases and deaths |
| *"tell me news"* | open the Times of India headlines |
| *"search butterfly images"* | run a Google search |
| *"tell me about BTS boy band using Wikipedia"* | read a 3-sentence Wikipedia summary |
| *"play Dynamite by BTS"* | find and play the song on YouTube |
| *"open Google"* / *"open Gmail"* / *"open YouTube"* | open the site in a new browser tab |
| *"take a photo"* | take a picture with your webcam |
| *"take a screenshot"* | save a screenshot of your screen |
| *"make me laugh"* | tell a programming joke |
| *"bye"* / *"stop"* | say goodbye and shut down |

On start-up AURA also greets you according to the time of day (good morning, afternoon or evening).

## Demo

**Take a screenshot**: saved to the `captures/` folder.

![Screenshot taken by AURA](docs/images/screenshot_taken.png)

**Take a photo**: captured from the webcam.

![Photo taken by AURA](docs/images/photo_taken.jpg)

**News**: opens the Times of India headlines.

![News page opened by AURA](docs/images/news_page.png)

**Search**: *"search butterfly images"* opens Google with that query.

![Images searched by AURA](docs/images/google_image_search.png)

**Open Google** and **open YouTube**:

![Google opened by AURA](docs/images/google_home.png)
![YouTube opened by AURA](docs/images/youtube_home.png)

## How it works

```mermaid
flowchart LR
    A["Microphone"] --> B["SpeechRecognition<br/>(Google Web Speech API)"]
    B --> C["Command matcher<br/>(keyword rules)"]
    C --> D["Skill<br/>time, weather, play, search, ..."]
    D --> E["Web APIs and libraries<br/>OpenWeatherMap, Wikipedia, pywhatkit"]
    D --> F["pyttsx3<br/>text to speech"]
    F --> G["Speaker"]
```

1. **Listen:** the microphone is opened and `SpeechRecognition` sends the audio to the Google Web Speech API, which returns text.
2. **Understand:** `assistant.py` checks the text against an ordered list of keyword rules. The first match decides which skill runs.
3. **Act:** the skill does the work (opens a page, calls an API, takes a photo, and so on).
4. **Speak:** `pyttsx3` reads the answer out loud, and AURA goes back to listening.

AURA's "understanding" is **rule-based keyword matching**, not machine learning. That makes it fast, predictable and easy to extend, but it also means you need to use phrases it knows (see the table above).

## Tech stack

| Library | Used for |
|---|---|
| `SpeechRecognition` + `PyAudio` | microphone input and speech-to-text |
| `pyttsx3` | offline text-to-speech |
| `pywhatkit` | playing songs on YouTube |
| `wikipedia` | Wikipedia summaries |
| `pyjokes` | jokes |
| `requests` | OpenWeatherMap and COVID-19 data |
| `ecapture` | webcam photos |
| `pyscreenshot` | screenshots |
| `webbrowser`, `datetime`, `os` (standard library) | opening sites, time, file handling |

## Getting started

```bash
# 1. Clone the repository
git clone https://github.com/janhvipawar01/AuraVox.git
cd AuraVox

# 2. (Optional) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start AURA (voice mode)
python main.py
```

No microphone or speakers handy? Use keyboard mode: `python main.py --text`

### Weather setup

The weather command needs a free [OpenWeatherMap API key](https://openweathermap.org/api). Set it as an environment variable (never put keys in the code):

```bash
export OPENWEATHER_API_KEY=your_key_here          # macOS / Linux
setx OPENWEATHER_API_KEY "your_key_here"          # Windows (reopen the terminal afterwards)
```

`.env.example` shows the variable name. Without a key, AURA simply says the weather service is not set up, and every other command still works.

### Troubleshooting

- **`pip install PyAudio` fails on Windows** with *"Cannot open include file"*: PyAudio needs a C compiler. Install a prebuilt wheel that matches your Python version instead, for example `pip install PyAudio-0.2.11-cp39-cp39-win_amd64.whl` for Python 3.9. A wheel for the wrong version gives *"not a supported wheel on this platform"*. Another option is `pip install pipwin` followed by `pipwin install pyaudio`.
- **Linux:** `sudo apt install portaudio19-dev espeak` before `pip install -r requirements.txt`.
- **macOS:** `brew install portaudio` first.
- **AURA keeps saying it did not understand:** speak clearly after the "Listening..." message appears, and check that your internet connection works, because recognition is online.

## Project structure

```
AuraVox/
├── aura/
│   ├── assistant.py     # keyword rules and the main loop
│   ├── skills.py        # one function per feature
│   └── io.py            # voice and keyboard interfaces
├── tests/
│   └── test_assistant.py
├── docs/images/         # screenshots used in this README
├── main.py              # entry point
├── requirements.txt
├── .env.example
├── LICENSE
└── README.md
```

## Tests

```bash
python -m unittest discover -s tests -v
```

The 19 tests need no microphone, speakers or internet connection. They use fake audio and mock the web APIs.

## What changed from the original project

The original mini project was a single script. This repository reorganizes it and fixes several issues:

- **Secrets:** the weather API key is now read from an environment variable and is no longer in the code.
- **Weather in °C:** the original reported temperature in Kelvin; it now uses metric units.
- **COVID numbers are spoken:** the original read out only the labels ("Total active cases") and not the numbers. The data now comes from the public [disease.sh](https://disease.sh) API.
- **Safer matching:** commands match whole words, so "display" no longer triggers the "play" command. Wikipedia and search queries are cleaned of filler words.
- **Clean exit and errors:** failed lookups give a spoken message instead of crashing the program.
- **Modular code, keyboard mode and unit tests:** none of these existed in the original.
- **Saved files:** photos and screenshots go to a `captures/` folder with timestamps instead of overwriting the same file.

## Limitations and future scope

- Speech recognition needs an internet connection and is set to Indian English (`en-in`).
- Rule-based matching has no memory of earlier commands.
- Ideas: a wake word ("Hey AURA"), offline recognition (for example Vosk), intent classification with machine learning, reminders and alarms, email and WhatsApp messages, and a mobile version.

## Publication

*"AURA - Your Virtual Assistant, at Your Service"*, ICCIML 2022 (Springer Publications).

## Team

Developed at **Terna Engineering College, Navi Mumbai** (University of Mumbai), Department of Computer Engineering, 2020-21.

- Janhvi Pawar
- Disha Shetty
- Aparna Ajith

**Guide:** Prof. Randeep Kaur Kahlon

## License

Released under the [MIT License](LICENSE).
