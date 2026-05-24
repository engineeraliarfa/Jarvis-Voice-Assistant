"""Jarvis voice assistant.

This script listens for a wake word, then processes voice commands.
Supported actions include opening websites, playing music, reading news,
and answering basic questions.
"""
from google import genai
import speech_recognition as sr
import webbrowser
import pyttsx3
import music_library
import requests
import os
import sounddevice as sd
import scipy.io.wavfile as wav

recognizer = sr.Recognizer()

newsapi = "YOUR_NEWS_API_HERE"
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE" 

def aiProcess(command):
    if not GEMINI_API_KEY or GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        return "Sir, please configure your Gemini API key first."
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"You are Jarvis, an advanced AI assistant. Keep your response very short, friendly, and under 2 sentences. User asked: {command}",
        )
        # Yeh line check karein ke sahi text return kar rahi hai
        return response.text if response.text else "I couldn't process that, Sir."
    except Exception as e:
        print(f"Gemini Error: {e}")
        return "I am having trouble connecting to my AI core, Sir."
def speak_old(text):
    """Speak text using a fresh engine instance."""
    engine = pyttsx3.init('sapi5')
    engine.say(text)
    engine.runAndWait()

def speak(text):
    """Speak text using a fresh engine instance."""
    try:
        engine = pyttsx3.init('sapi5')
        voices = engine.getProperty('voices')
        if voices:
            engine.setProperty('voice', voices[0].id)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Audio Output Error: {e}")

# Basic Q&A responses for common questions
basic_qa = {
    "how are you": "I am fine, how are you sir?",
    "who are you": "I am Jarvis, your virtual assistant sir.",
    "what is your name": "My name is Jarvis sir.",
    "hello": "Hello sir, how can I help you?",
    "hi": "Hi sir, how can I help you?",
    "good morning": "Good morning sir. How are you?",
    "good afternoon": "Good afternoon sir. How can I assist you?",
    "good evening": "Good evening sir. How are you doing?",
    "what time is it": "I am not sure about the current time sir.",
    "what is the date": "I am not sure about the current date sir.",
    "thank you": "You are welcome sir.",
    "thanks": "You are welcome sir.",
    "bye": "Goodbye sir, have a nice day!",
    "goodbye": "Goodbye sir, have a nice day!",
    "see you later": "See you later sir!",
    "how can you help me": "I can open websites, play music, read news, and answer basic questions sir.",
    "what can you do": "I can open websites, play music, read news, and answer basic questions sir."
}


def processCommand(c):
    """Handle commands and choose the correct action."""
    # Use lowercase text for simpler command matching.
    lc = c.lower()

    if "open google" in lc:
        webbrowser.open("https://www.google.com")
    elif "open facebook" in lc:
        webbrowser.open("https://www.facebook.com")
    elif "open youtube" in lc:
        webbrowser.open("https://www.youtube.com")
    elif "open tiktok" in lc:
        webbrowser.open("https://www.tiktok.com")
    elif "play" in lc:
        # Look for a song name in the music library and open the URL.
        song_played = False
        for song_name in music_library.music.keys():
            if song_name.lower() in lc:
                link = music_library.music[song_name]
                speak(f"Playing {song_name} Sir...")
                webbrowser.open(link)
                song_played = True
                break
        if not song_played:
            speak("Song not found in your music library, Sir.")
    elif "news" in lc:
        # Fetch the top headlines from NewsAPI and speak each title.
        r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        if r.status_code == 200:
            data = r.json()
            articles = data.get("articles", [])
            for article in articles:
                speak(article["title"])
    else:
        response_found = False
        for question, answer in basic_qa.items():
            if question in lc:
                speak(answer)
                print(answer)
                response_found = True
                break
        
        if not response_found:
            print("Consulting Gemini AI Core...")
            ai_response = aiProcess(c)
            print(f"Jarvis AI Said: {ai_response}") 
            speak(ai_response) 
def listen_live(duration=5, phrase_time_limit=4):
    """Listen from the microphone and return transcribed text.

    Accepts `duration` to match callers in the codebase (maps to recognizer.listen's
    `timeout` parameter). Returns an empty string on any recognition/IO error.
    """
    with sr.Microphone() as source:
        # Dynamic ambient noise adjustment to improve recognition in different environments.
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        try:
            audio = recognizer.listen(source, timeout=duration, phrase_time_limit=phrase_time_limit)
            print("Processing...")
            text = recognizer.recognize_google(audio)
            return text
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except Exception as e:
            print(f"Error: {e}")
            return ""


if __name__ == "__main__":
    # Startup message when the script is run directly.
    print("Starting Jarvis voice assistant...")
    speak("Initializing Jarvis....")
    while True:
        print("Recognizing....")
        try:
            # Listen for the wake word for a few seconds.
            word = listen_live(duration=3)
            print(f"Heard: {word}")
            # Use substring detection so phrases like "hey jarvis" are recognized.
            if "jarvis" in word.lower():
                # Wake word detected: respond and listen for the real command.
                speak("Yes sir")
                print("Jarvis active...")
                command = listen_live(duration=3)
                print(f"Command: {command}")
                processCommand(command)
        except Exception as e:
            # Print errors and continue listening instead of crashing.
            print("Error; {0}".format(e))