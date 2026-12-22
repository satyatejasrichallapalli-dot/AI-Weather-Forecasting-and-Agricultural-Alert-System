"""Open-Meteo client with geocoding, retries, caching, and Telugu WMO codes."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
CACHE_DIR = Path.home() / ".cache" / "farm_weather_bloom"

WMO_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle", 53: "Moderate drizzle",
    55: "Dense drizzle", 56: "Light freezing drizzle", 57: "Dense freezing drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain", 66: "Light freezing rain",
    67: "Heavy freezing rain", 71: "Slight snow fall", 73: "Moderate snow fall",
    75: "Heavy snow fall", 77: "Snow grains", 80: "Slight rain showers",
    81: "Moderate rain showers", 82: "Violent rain showers", 85: "Slight snow showers",
    86: "Heavy snow showers", 95: "Thunderstorm", 96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}

WMO_CODES_TE = {
    0: "నిర్మలమైన ఆకాశం", 1: "ఎక్కువగా నిర్మలంగా", 2: "పాక్షికంగా మేఘావృతం", 3: "మేఘావృతం",
    45: "పొగమంచు", 48: "దట్టమైన పొగమంచు", 51: "తేలికపాటి జల్లులు", 53: "మధ్యస్థ జల్లులు",
    55: "దట్టమైన జల్లులు", 56: "చలితో కూడిన జల్లులు", 57: "తీవ్రమైన చలి జల్లులు",
    61: "తేలికపాటి వర్షం", 63: "మధ్యస్థ వర్షం", 65: "భారీ వర్షం", 66: "చలి వర్షం",
    67: "భారీ చలి వర్షం", 71: "తేలికపాటి మంచు", 73: "మధ్యస్థ మంచు",
    75: "భారీ మంచు", 77: "మంచు రేణువులు", 80: "తేలికపాటి వర్షపు జల్లులు",
    81: "మధ్యస్థ వర్షపు జల్లులు", 82: "తీవ్రమైన వర్షపు జల్లులు", 85: "తేలికపాటి మంచు జల్లులు",
    86: "భారీ మంచు జల్లులు", 95: "ఉరుములు మెరుపులతో కూడిన వర్షం",
    96: "వడగండ్లతో కూడిన ఉరుముల వర్షం", 99: "భారీ వడగండ్లు, ఉరుముల వర్షం",
}

# WeatherAPI condition text -> Telugu translation for common Indian conditions
CONDITION_TE_MAP = {
    "sunny": "ఎండగా ఉంది",
    "clear": "నిర్మలమైన ఆకాశం",
    "partly cloudy": "పాక్షికంగా మేఘావృతం",
    "cloudy": "మేఘావృతం",
    "overcast": "దట్టమైన మేఘాలు",
    "mist": "పల్చని పొగమంచు",
    "fog": "పొగమంచు",
    "haze": "మసక వాతావరణం",
    "smoky": "మసక/పొగ వాతావరణం",
    "patchy rain": "అక్కడక్కడ వర్షం",
    "light drizzle": "తేలికపాటి జల్లులు",
    "light rain": "తేలికపాటి వర్షం",
    "moderate rain": "మధ్యస్థ వర్షం",
    "heavy rain": "భారీ వర్షం",
    "torrential rain": "అతి భారీ వర్షం",
    "thunder": "ఉరుములు మెరుపులు",
    "storm": "తుఫాను వర్షం",
    "shower": "వర్షపు జల్లులు",
}


def translate_sky_te(sky_en: str, wmo_code: int | None = None) -> str:
    if wmo_code is not None and wmo_code in WMO_CODES_TE:
        return WMO_CODES_TE[wmo_code]
    low = (sky_en or "").strip().lower()
    if not low:
        return ""
    for needle, te_val in CONDITION_TE_MAP.items():
        if needle in low:
            return te_val
    return sky_en


class WeatherAPIError(RuntimeError):
    """Raised when geocoding or forecast requests fail."""


@dataclass(frozen=True)
class Location:
    name: str
    country: str
    latitude: float
    longitude: float
    timezone: str
    admin1: str = ""


class OpenMeteoClient:
    def __init__(self, timeout_seconds: float = 8, max_retries: int = 2,
                 cache_ttl_seconds: int = 600, cache_dir: Path = CACHE_DIR):
        self.timeout = timeout_seconds
        self.max_retries = max(1, max_retries)
        self.ttl = cache_ttl_seconds
        self.cache_dir = cache_dir

    def _get_json(self, base_url: str, params: dict[str, Any]) -> dict[str, Any]:
        url = f"{base_url}?{urlencode(params)}"
        path = self.cache_dir / (hashlib.sha256(url.encode()).hexdigest() + ".json")
        if self.ttl > 0:
            try:
                saved = json.loads(path.read_text(encoding="utf-8"))
                if time.time() - float(saved["cached_at"]) <= self.ttl:
                    return saved["data"]
            except (OSError, ValueError, KeyError, TypeError):
                pass

        error: Exception | None = None
        for attempt in range(self.max_retries):
            try:
                request = Request(url, headers={"User-Agent": "farm-weather-alert/2.0"})
                with urlopen(request, timeout=self.timeout) as reply:
                    data = json.loads(reply.read().decode("utf-8"))
                if not isinstance(data, dict) or data.get("error"):
                    raise WeatherAPIError("Open-Meteo returned an invalid reply")
                break
            except (OSError, ValueError, WeatherAPIError) as exc:
                error = exc
                if isinstance(exc, HTTPError) and 400 <= exc.code < 500 and exc.code != 429:
                    raise WeatherAPIError(f"Request rejected: {exc}") from exc
                if attempt + 1 < self.max_retries:
                    time.sleep(0.5 * 2 ** attempt)
        else:
            raise WeatherAPIError(f"Request failed: {error}")

        if self.ttl > 0:
            try:
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps({"cached_at": time.time(), "data": data}), encoding="utf-8")
            except OSError:
                pass
        return data

    def geocode(self, city: str) -> Location:
        if not city.strip():
            raise ValueError("City name cannot be empty.")
        data = self._get_json(GEOCODING_URL, {"name": city.strip(), "count": 1})
        if not data.get("results"):
            raise WeatherAPIError(f"No matching location found for '{city}'.")
        top = data["results"][0]
        return Location(
            top.get("name", city),
            top.get("country", ""),
            float(top["latitude"]),
            float(top["longitude"]),
            top.get("timezone", "auto"),
            top.get("admin1", ""),
        )

    def geocode_india(self, query: str, count: int = 20) -> list[dict[str, Any]]:
        if not query.strip():
            return []
        data = self._get_json(GEOCODING_URL, {
            "name": query.strip(),
            "count": count,
            "countryCode": "IN",
        })
        return data.get("results") or []

    def forecast(self, latitude: float, longitude: float, days: int = 7) -> dict[str, Any]:
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise ValueError("Latitude or longitude is out of range.")
        if not 1 <= days <= 16:
            raise ValueError("Days must be between 1 and 16.")
        return self._get_json(FORECAST_URL, {
            "latitude": latitude,
            "longitude": longitude,
            "timezone": "Asia/Kolkata",
            "forecast_days": days,
            "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "precipitation_sum,precipitation_probability_max,wind_speed_10m_max,"
                "et0_fao_evapotranspiration,relative_humidity_2m_mean"
            ),
            "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,precipitation,wind_speed_10m,weather_code",
        })


def format_report(location: Location, payload: dict[str, Any]) -> str:
    now = payload.get("current", {})
    sky = WMO_CODES.get(now.get("weather_code"), "Unknown")
    return (f"{location.name}, {location.country}\n"
            f"Updated: {now.get('time', 'N/A')}\n"
            f"Now: {now.get('temperature_2m', 'N/A')}°C, {sky}\n"
            f"Humidity: {now.get('relative_humidity_2m', 'N/A')}% | "
            f"Wind: {now.get('wind_speed_10m', 'N/A')} km/h | "
            f"Rain: {now.get('precipitation', 'N/A')} mm")


def main() -> int:
    parser = argparse.ArgumentParser(description="Current weather for a city")
    parser.add_argument("city")
    client = OpenMeteoClient()
    try:
        place = client.geocode(parser.parse_args().city)
        print(format_report(place, client.forecast(place.latitude, place.longitude, 7)))
    except (WeatherAPIError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
