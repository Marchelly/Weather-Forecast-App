
import requests
from datetime import datetime

# Bakı koordinatları
LATITUDE = 40.4093
LONGITUDE = 49.8671

API_URL = "https://api.open-meteo.com/v1/forecast"

PARAMS = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "current": [
        "temperature_2m",
        "relative_humidity_2m",
        "apparent_temperature",
        "precipitation",
        "weather_code",
        "wind_speed_10m"
    ],
    "daily": [
        "temperature_2m_max",
        "temperature_2m_min",
        "precipitation_probability_max",
        "weather_code"
    ],
    "timezone": "Asia/Baku",
    "forecast_days": 7
}

def get_weather():
    try:
        response = requests.get(
            API_URL,
            params=PARAMS,
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        current = data["current"]
        daily = data["daily"]

        print("\n====== BAKI HAVA PROQNOZU ======\n")

        print("Tarix:", current["time"])
        print("Temperatur:", current["temperature_2m"], "°C")
        print("Hiss edilən:", current["apparent_temperature"], "°C")
        print("Rütubət:", current["relative_humidity_2m"], "%")
        print("Külək:", current["wind_speed_10m"], "km/h")
        print("Yağıntı:", current["precipitation"], "mm")
        print("Hava kodu:", current["weather_code"])

        print("\n====== 7 GÜNLÜK PROQNOZ ======\n")

        for i, date in enumerate(daily["time"]):
            print("Tarix:", date)
            print("Maksimum temperatur:",
                  daily["temperature_2m_max"][i], "°C")
            print("Minimum temperatur:",
                  daily["temperature_2m_min"][i], "°C")
            print("Yağıntı ehtimalı:",
                  daily["precipitation_probability_max"][i], "%")
            print("-----------------------------")

    except requests.exceptions.Timeout:
        print("Xəta: API sorğusu vaxtı bitdi.")

    except requests.exceptions.HTTPError as error:
        print("HTTP xətası:", error)

    except requests.exceptions.RequestException as error:
        print("Bağlantı xətası:", error)

    except (KeyError, ValueError, IndexError) as error:
        print("Məlumat emalı xətası:", error)


if __name__ == "__main__":
    get_weather()
