import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import os
import pyjokes
import requests
import openmeteo_requests
from dotenv import load_dotenv

load_dotenv()

r = sr.Recognizer()
openmeteo = openmeteo_requests.Client()

def speak(text):
    print(f"Assistant: {text}")
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except:
        print("Speech output not supported in Colab.")

def wish_user():
    hour = int(datetime.datetime.now().hour)
    if hour < 12:
        speak("Good Morning!")
    elif hour < 18:
        speak("Good Afternoon!")
    else:
        speak("Good Evening!")
    speak("I am your voice assistant. How can I help you today?")

def take_command():
    with sr.Microphone() as source:
        print("Listening")
        r.adjust_for_ambient_noise(source, 0.5)
        audio_text = r.listen(source)
        print("Processing...")
        # recoginze_() method will throw a request
        # error if the API is unreachable,
        # hence using exception handling

        try:
            # Clean up the output: convert to lowercase and remove leading/trailing spaces
            query = r.recognize_google(audio_text).lower().strip()
            print(f"You said: {query}")
            return query
        except sr.UnknownValueError:
            print("System: Could not understand audio.")
            return ""
        except sr.RequestError:
            print("System: API unavailable.")
            return ""
def get_recipe():
    url = "https://www.themealdb.com/api/json/v1/1/filter.php?i=chicken_breast"
    try:
        recipe_response = requests.get(url).json()
        meals = recipe_response.get('meals')

        if meals:
            recipe_names = [meal["strMeal"] for meal in meals[:10]]
            recipe_list = ", ".join(recipe_names)
            return f"I found some chicken breast recipes: {recipe_list}"
        else:
            return "I couldn't find any recipes for chicken breast."

    except Exception as e:
        print(f"Recipe API Error: {e}")
        return "Sorry, I am unable to retrieve recipes."


def get_weather():
    url = "https://api.open-meteo.com/v1/forecast"

    try:
        geo_response = requests.get("http://ip-api.com/json/").json()

        if geo_response.get("status") == "success":
            lat = geo_response.get("lat")
            lon = geo_response.get("lon")
            city = geo_response.get("city")
            print(f"System: Detected location: {city} {lat} {lon}")

        params = {
            "latitude": 40.76,
            "longitude": -111.89,
            "hourly": ["temperature_2m", "precipitation", "wind_speed_10m"],
            "current": ["temperature_2m", "relative_humidity_2m"],
            "temperature_unit" : "fahrenheit",
        }
        try:
            responses = openmeteo.weather_api(url, params=params)
            response = responses[0]
            current = response.Current()

            current_temp = round(current.Variables(0).Value(), 1)
            current_humidity = round(current.Variables(1).Value())

            weather_report = f"The current temperature is {current_temp} degrees Fahrenheit, with a relative humidity of {current_humidity} percent."
            return weather_report

        except Exception as e:
            print(f"Weather API Error: {e}")
            return "Sorry, I am currently unable to retrieve the weather data."
    except Exception as e:
        print(e)

def get_nasa_picture_of_day():
    api_key = os.getenv("NASA_API_KEY", "DEMO_KEY")
    url = f"https://api.nasa.gov/planetary/apod?api_key={api_key}"
    try:
        nasa_response = requests.get(url)
        if nasa_response.status_code == 200:
            data = nasa_response.json()
            title = data.get("title", "NASA Astronomy Picture of the Day")
            media_url = data.get("url")
            media_type = data.get("media_type", "image")

            if media_url:
                webbrowser.open_new(media_url)
                return f"Opening NASA's Astronomy Picture of the Day titled: {title}"
            else:
                return "Could not find the image URL in NASA's response"
        else:
            return "Failed to fetch data from NASA API"

    except Exception as e:
        print(f"Nasa image API Error: {e}")
        return "Sorry, I am unable to retrieve NASA images"



def run_assistant():
    wish_user()
    while True:
        query = take_command()


        if 'what is' in query:
            speak("Searching Wikipedia...")
            query = query.replace("wikipedia", "")
            try:
                result = wikipedia.summary(query, sentences=2)
                speak("According to Wikipedia:")
                speak(result)
            except:
                speak("Sorry, I couldn't find anything.")

        elif 'open youtube' in query:
            speak("Opening YouTube...")
            webbrowser.open("https://www.youtube.com/")

        elif 'open google' in query:
            speak("Opening Google...")
            webbrowser.open("https://www.google.com/")

        elif 'open spotify' in query:
            speak("Opening Spotify...")
            webbrowser.open("https://open.spotify.com/")

        elif 'weather' in query:
            speak('Checking weather...')
            weather_text = get_weather()
            speak(weather_text)
            
        elif 'recipe' in query:
            speak('Finding recipes...')
            recipe_text = get_recipe()
            speak(recipe_text)

        elif 'nasa' in query:
            speak('Fetching NASA Astronomy Picture of the Day..')
            apod_text = get_nasa_picture_of_day()
            speak(apod_text)


        elif 'time' in query:
            strTime = datetime.datetime.now().strftime("%H:%M:%S")
            speak(f"The current time is {strTime}")

        elif 'joke' in query:
            joke = pyjokes.get_joke()
            speak(joke)


        elif 'exit' in query or 'bye' in query:
            speak("Goodbye! Have a nice day!")
            break

        else:
            speak("Sorry, I didn't understand that. Try again.")

run_assistant()
