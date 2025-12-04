"""Weather agent implementation with current weather and forecast support."""
from typing import Any

import httpx

from app.agents.base import BaseAgent


class WeatherAgent(BaseAgent):
    """Agent for fetching weather information.
    
    Supports:
    - get_current_weather(city, units) - 取得目前天氣
    - get_forecast(city, days, units) - 取得未來天氣預報
    """

    name = "weather"
    description = "Get current weather or forecast for a location. Supports temperature in Celsius (metric) or Fahrenheit (imperial)."

    # Using Open-Meteo API (free, no API key required)
    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

    # Weather code descriptions
    WEATHER_CODES = {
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

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["current", "forecast"],
                    "default": "current",
                    "description": "Action type: 'current' for current weather, 'forecast' for multi-day forecast",
                },
                "city": {
                    "type": "string",
                    "description": "City name or location (e.g., 'Tokyo', 'New York', 'Taipei')",
                },
                "units": {
                    "type": "string",
                    "enum": ["metric", "imperial"],
                    "default": "metric",
                    "description": "Temperature units: 'metric' for Celsius, 'imperial' for Fahrenheit",
                },
                "days": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 7,
                    "default": 3,
                    "description": "Number of forecast days (1-7, only for 'forecast' action)",
                },
            },
            "required": ["city"],
        }

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute weather query."""
        action = input_data.get("action", "current")
        city = input_data.get("city", "")
        units = input_data.get("units", "metric")
        days = input_data.get("days", 3)

        if not city:
            return {"error": "City is required"}

        # Geocode the location
        geo_result = await self._geocode_location(city)
        if "error" in geo_result:
            return geo_result

        lat = geo_result["latitude"]
        lon = geo_result["longitude"]
        location_name = geo_result["location_name"]

        if action == "forecast":
            return await self._get_forecast(lat, lon, location_name, units, days)
        else:
            return await self._get_current_weather(lat, lon, location_name, units)

    async def _geocode_location(self, city: str) -> dict[str, Any]:
        """Geocode a city name to coordinates."""
        async with httpx.AsyncClient() as client:
            geo_response = await client.get(
                self.GEOCODING_URL,
                params={"name": city, "count": 1, "language": "en"},
                timeout=10.0,
            )
            geo_data = geo_response.json()

            if not geo_data.get("results"):
                return {"error": f"Location '{city}' not found"}

            result = geo_data["results"][0]
            return {
                "latitude": result["latitude"],
                "longitude": result["longitude"],
                "location_name": f"{result.get('name', city)}, {result.get('country', '')}",
            }

    async def _get_current_weather(
        self, lat: float, lon: float, location_name: str, units: str
    ) -> dict[str, Any]:
        """Get current weather for coordinates."""
        temp_unit = "fahrenheit" if units == "imperial" else "celsius"
        wind_unit = "mph" if units == "imperial" else "kmh"

        async with httpx.AsyncClient() as client:
            weather_response = await client.get(
                self.WEATHER_URL,
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,apparent_temperature",
                    "temperature_unit": temp_unit,
                    "wind_speed_unit": wind_unit,
                    "timezone": "auto",
                },
                timeout=10.0,
            )
            weather_data = weather_response.json()

        current = weather_data.get("current", {})
        weather_code = current.get("weather_code", 0)
        temp_symbol = "°F" if units == "imperial" else "°C"
        wind_symbol = "mph" if units == "imperial" else "km/h"

        return {
            "action": "current",
            "location": location_name,
            "temperature": f"{current.get('temperature_2m', 'N/A')}{temp_symbol}",
            "feels_like": f"{current.get('apparent_temperature', 'N/A')}{temp_symbol}",
            "humidity": f"{current.get('relative_humidity_2m', 'N/A')}%",
            "weather": self.WEATHER_CODES.get(weather_code, "Unknown"),
            "wind_speed": f"{current.get('wind_speed_10m', 'N/A')} {wind_symbol}",
            "units": units,
        }

    async def _get_forecast(
        self, lat: float, lon: float, location_name: str, units: str, days: int
    ) -> dict[str, Any]:
        """Get weather forecast for coordinates."""
        temp_unit = "fahrenheit" if units == "imperial" else "celsius"
        wind_unit = "mph" if units == "imperial" else "kmh"

        async with httpx.AsyncClient() as client:
            weather_response = await client.get(
                self.WEATHER_URL,
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max",
                    "temperature_unit": temp_unit,
                    "wind_speed_unit": wind_unit,
                    "timezone": "auto",
                    "forecast_days": days,
                },
                timeout=10.0,
            )
            weather_data = weather_response.json()

        daily = weather_data.get("daily", {})
        temp_symbol = "°F" if units == "imperial" else "°C"
        wind_symbol = "mph" if units == "imperial" else "km/h"

        forecast_list = []
        dates = daily.get("time", [])
        for i, date in enumerate(dates):
            weather_code = daily.get("weather_code", [])[i] if i < len(daily.get("weather_code", [])) else 0
            forecast_list.append({
                "date": date,
                "weather": self.WEATHER_CODES.get(weather_code, "Unknown"),
                "temp_max": f"{daily.get('temperature_2m_max', [])[i] if i < len(daily.get('temperature_2m_max', [])) else 'N/A'}{temp_symbol}",
                "temp_min": f"{daily.get('temperature_2m_min', [])[i] if i < len(daily.get('temperature_2m_min', [])) else 'N/A'}{temp_symbol}",
                "precipitation_chance": f"{daily.get('precipitation_probability_max', [])[i] if i < len(daily.get('precipitation_probability_max', [])) else 'N/A'}%",
                "wind_speed_max": f"{daily.get('wind_speed_10m_max', [])[i] if i < len(daily.get('wind_speed_10m_max', [])) else 'N/A'} {wind_symbol}",
            })

        return {
            "action": "forecast",
            "location": location_name,
            "days": days,
            "units": units,
            "forecast": forecast_list,
        }
