"""Weather agent implementation."""
from typing import Any

import httpx

from app.agents.base import BaseAgent


class WeatherAgent(BaseAgent):
    """Agent for fetching weather information."""

    name = "weather"
    description = "Get current weather information for a location including temperature, humidity, weather conditions, and wind speed."

    # Using Open-Meteo API (free, no API key required)
    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City name or location to get weather for (e.g., 'Tokyo', 'New York', 'Taipei')",
                }
            },
            "required": ["location"],
        }

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Get weather for a location."""
        location = input_data.get("location", "")
        if not location:
            return {"error": "Location is required"}

        async with httpx.AsyncClient() as client:
            # First, geocode the location
            geo_response = await client.get(
                self.GEOCODING_URL,
                params={"name": location, "count": 1, "language": "en"},
            )
            geo_data = geo_response.json()

            if not geo_data.get("results"):
                return {"error": f"Location '{location}' not found"}

            result = geo_data["results"][0]
            lat = result["latitude"]
            lon = result["longitude"]
            location_name = result.get("name", location)
            country = result.get("country", "")

            # Get weather data
            weather_response = await client.get(
                self.WEATHER_URL,
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                    "timezone": "auto",
                },
            )
            weather_data = weather_response.json()

            current = weather_data.get("current", {})

            # Map weather codes to descriptions
            weather_codes = {
                0: "Clear sky",
                1: "Mainly clear",
                2: "Partly cloudy",
                3: "Overcast",
                45: "Foggy",
                48: "Depositing rime fog",
                51: "Light drizzle",
                53: "Moderate drizzle",
                55: "Dense drizzle",
                61: "Slight rain",
                63: "Moderate rain",
                65: "Heavy rain",
                71: "Slight snow",
                73: "Moderate snow",
                75: "Heavy snow",
                80: "Slight rain showers",
                81: "Moderate rain showers",
                82: "Violent rain showers",
                95: "Thunderstorm",
                96: "Thunderstorm with slight hail",
                99: "Thunderstorm with heavy hail",
            }

            weather_code = current.get("weather_code", 0)
            weather_desc = weather_codes.get(weather_code, "Unknown")

            return {
                "location": f"{location_name}, {country}",
                "temperature": f"{current.get('temperature_2m', 'N/A')}°C",
                "humidity": f"{current.get('relative_humidity_2m', 'N/A')}%",
                "weather": weather_desc,
                "wind_speed": f"{current.get('wind_speed_10m', 'N/A')} km/h",
            }
