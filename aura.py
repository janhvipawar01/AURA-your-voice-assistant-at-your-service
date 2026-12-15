import speech_recognition as sr
import pyttsx3
import pywhatkit
import datetime
import wikipedia
import pyjokes
import requests
import json
import os
import time
import subprocess
from covid import Covid
from ecapture import ecapture as ec
import webbrowser
import pyscreenshot as ImageGrab
global command

listener = sr.Recognizer()
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice',voices[1].id)
    
def talk(text):

    engine.say(text)
    engine.runAndWait()

def wishMe():
    hour=datetime.datetime.now().hour
    if hour>=0 and hour<12:
        print("Hello,Good Morning")
        talk("Hello,Good Morning")
        
    elif hour>=12 and hour<18:
        print("Hello, Good Afternoon")
        talk("Hello, Good Afternoon")
        
    else:
        print("Hello, Good Evening")
        talk("Hello, Good Evening")
        


def take_command():
    
        with sr.Microphone() as source:
            listener.adjust_for_ambient_noise(source, duration=1)
            print("Listening...")
            voice=listener.listen(source)
            try:
                command=listener.recognize_google(voice,language='en-in')
                print(f"{command}\n")
            except Exception as e:
                talk("Pardon me, please say that again")
                return "None"
            return command

wishMe()
print('I am AURA how can i help you')
talk('I am AURA how can i help you')

if __name__=='__main__':

    while True:
        command = take_command().lower()
        if command==0:
            continue    
    
        if "good bye" in command or "bye" in command or "stop" in command:
            print('your personal assistant AURA is shutting down, Good bye')
            talk('your personal assistant AURA is shutting down, Good bye')
            break
        
        if 'can you' in command:
            print("i can do many things, i can play songs, i can tell you time, information and many more")
            talk("i can do many things, i can play songs, i can tell you time, information and many more")

        elif 'open youtube' in command:
            webbrowser.open_new_tab("https://www.youtube.com")
            print("youtube is open now")
            talk("youtube is open now")
            time.sleep(10)

        elif 'covid' in command:
            covid = Covid()
            print('Total active cases : ',covid.get_total_active_cases())
            print('Total deaths : ',covid.get_total_deaths())
            print('Total confirmed cases : ',covid.get_total_confirmed_cases())
            print('Total recovered cases : ',covid.get_total_recovered())
            talk("Total active cases ")
            talk('Total deaths')
            talk('Total confirmed cases')
            talk('Total recovered cases')

        elif 'open google' in command:
            webbrowser.open_new_tab("https://www.google.com")
            print("Google Chrome opened now")
            talk("Google chrome is opening now")
            time.sleep(10)

        elif 'open gmail' in command:
            webbrowser.open_new_tab("https://accounts.google.com")
            print("Google Mail is opening now")
            talk("Google Mail open now")
            time.sleep(10)

        elif "weather" in command:
            api_key="8ef61edcf1c576d65d836254e11ea420"
            base_url="https://api.openweathermap.org/data/2.5/weather?"
            talk("whats the city name")
            city_name=take_command()
            complete_url=base_url+"appid="+api_key+"&q="+city_name
            response = requests.get(complete_url)
            x=response.json()
            if x["cod"]!="404":
                y=x["main"]
                current_temperature = y["temp"]
                current_humidiy = y["humidity"]
                z = x["weather"]
                weather_description = z[0]["description"]
                print(" Temperature in kelvin unit = " +
                      str(current_temperature) +
                      "\n humidity (in percentage) = " +
                      str(current_humidiy) +
                      "\n description = " +
                      str(weather_description))
                talk(" Temperature in kelvin unit is " +
                     str(current_temperature) +
                     "\n humidity in percentage is " +
                     str(current_humidiy) +
                     "\n description  " +
                     str(weather_description))
               

            else:
                talk(" City Not Found ")
        
        elif 'play' in command:
            song = command.replace('play','')
            print('playing')
            talk('Playing' + song)
            pywhatkit.playonyt(song)

        elif "camera" in command or "take a photo" in command:
            ec.capture(0,False,"img.jpg")
            print("Smile please,photo taken")
            talk("Smile please,photo taken")

        elif 'take a screenshot' in command:
            im = ImageGrab.grab()
            im.save("fullscreen.png")
            print("ScreenShot taken")
            talk("ScreenShot taken")
     

        elif 'time' in command:
            strTime=datetime.datetime.now().strftime("%H:%M:%S")
            print(f"the time is {strTime}")
            talk(f"the time is {strTime}")


        elif 'news' in command:
            news = webbrowser.open_new_tab("https://timesofindia.indiatimes.com/home/headlines")
            print('Here are some headlines from the Times of India,Happy reading')
            talk('Here are some headlines from the Times of India,Happy reading')
            time.sleep(6)

        elif 'search'  in command:
            command = command.replace("search", "")
            webbrowser.get().open_new_tab('https://google.com/search?q='+command)
            print("searching"+command)
            talk("searching"+command)
            time.sleep(7)
                        
        if 'wikipedia' in command:
            print('Searching Wikipedia...')
            talk('Searching Wikipedia...')
            command =command.replace("wikipedia", "")
            results = wikipedia.summary(command, sentences=3)
            talk("According to Wikipedia")
            print(results)
            talk(results)

        elif 'search' in command:
            command = command.replace("search", "")
            webbrowser.open_new_tab(command)
            time.sleep(5)

        elif 'make me laugh' in command or "tell a joke" in command or "tell me a joke" in command:
            laugh = pyjokes.get_joke()
            print(laugh)
            talk(laugh)
        
                    
time.sleep(3)


