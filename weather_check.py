
import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def parse_json(response):
    """Convert an API response into Python data."""
    return response.json()


def get_city_coordinates(city):
    """Find the latitude and longitude of a city."""

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        GEOCODING_URL,
        params=params,
        timeout=10
    )
    response.raise_for_status()

    data = parse_json(response)
    results = data.get("results", [])

    if not results:
        return None

    return results[0]


def get_weather(latitude, longitude):
    """Fetch the current weather for the given coordinates."""

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "apparent_temperature,"
            "relative_humidity_2m,"
            "wind_speed_10m,"
            "weather_code"
        ),
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh"
    }

    response = requests.get(
        WEATHER_URL,
        params=params,
        timeout=10
    )
    response.raise_for_status()

    return parse_json(response)


def get_weather_condition(code):
    """Convert the WMO weather code into readable words."""

    conditions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snowfall",
        73: "Moderate snowfall",
        75: "Heavy snowfall",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail"
    }

    return conditions.get(code, "Unknown weather condition")


def display_weather(city):
    """Find a city and display its current weather."""

    location = get_city_coordinates(city)

    if location is None:
        print(f"\nSorry! Could not find the city: {city}")
        return

    latitude = location["latitude"]
    longitude = location["longitude"]

    weather_data = get_weather(latitude, longitude)
    current = weather_data["current"]

    condition = get_weather_condition(
        current["weather_code"]
    )

    print("\n" + "=" * 40)
    print(f" WEATHER REPORT: {location['name']}")
    print("=" * 40)

    if location.get("admin1"):
        print(f"Region      : {location['admin1']}")

    if location.get("country"):
        print(f"Country     : {location['country']}")

    print(f"Temperature : {current['temperature_2m']} °C")
    print(f"Feels Like  : {current['apparent_temperature']} °C")
    print(f"Condition   : {condition}")
    print(f"Humidity    : {current['relative_humidity_2m']} %")
    print(f"Wind Speed  : {current['wind_speed_10m']} km/h")
    print(f"Updated at  : {current['time']}")

    print("=" * 40)


def main():
    print("========================================")
    print("       LIVE WEATHER CHECK")
    print("========================================")

    while True:
        print("\n1. Check weather")
        print("2. Compare multiple cities")
        print("3. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            city = input("Enter city name: ").strip()

            if not city:
                print("Please enter a city name.")
                continue

            try:
                display_weather(city)

            except requests.exceptions.Timeout:
                print("Request timed out. Please try again.")

            except requests.exceptions.RequestException as error:
                print("Network/API error:", error)

            except (ValueError, KeyError, TypeError):
                print("Could not read the weather data. Try again.")

        elif choice == "2":
            cities = input(
                "Enter city names separated by commas: "
            ).strip()

            city_list = [
                city.strip()
                for city in cities.split(",")
                if city.strip()
            ]

            if len(city_list) < 2:
                print("Please enter at least two city names.")
                continue

            for city in city_list:
                try:
                    display_weather(city)

                except requests.exceptions.Timeout:
                    print(f"Request timed out for {city}.")

                except requests.exceptions.RequestException:
                    print(f"Could not connect to the API for {city}.")

                except (ValueError, KeyError, TypeError):
                    print(f"Could not read weather data for {city}.")

        elif choice == "3":
            print("Thank you for using Live Weather Check!")
            break

        else:
            print("Invalid choice. Please select 1, 2, or 3.")


if __name__ == "__main__":
    main()
