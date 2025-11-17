import requests
import os

# Placeholder API key
OPENWEATHER_API_KEY = 'YOUR_OPENWEATHER_API_KEY_PLACEHOLDER'


def get_weather_for_city(city: str):
    # Simple wrapper that uses OpenWeatherMap current weather API. If key is placeholder, return dummy data.
    if OPENWEATHER_API_KEY.startswith('YOUR_'):
        return {'temp': 28.5, 'humidity': 70, 'rain': 0}
    try:
        url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&appid={OPENWEATHER_API_KEY}'
        r = requests.get(url, timeout=5)
        j = r.json()
        weather = {
            'temp': j['main']['temp'],
            'humidity': j['main']['humidity'],
            'rain': j.get('rain', {}).get('1h', 0)
        }
        return weather
    except Exception:
        return {'temp': None, 'humidity': None, 'rain': None}
