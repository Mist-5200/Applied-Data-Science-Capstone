#!/usr/bin/env python3
"""Query current weather using Open-Meteo's free APIs."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_json(url: str) -> dict:
    with urllib.request.urlopen(url) as response:
        return json.load(response)


def geocode(city: str) -> dict:
    params = urllib.parse.urlencode({"name": city, "count": 1, "language": "en", "format": "json"})
    url = f"{GEOCODE_URL}?{params}"
    data = fetch_json(url)
    results = data.get("results")
    if not results:
        raise ValueError(f"No results found for city '{city}'.")
    return results[0]


def fetch_weather(latitude: float, longitude: float) -> dict:
    params = urllib.parse.urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current_weather": "true",
            "timezone": "auto",
        }
    )
    url = f"{WEATHER_URL}?{params}"
    return fetch_json(url)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Query current weather by city name.")
    parser.add_argument("city", help="City name to look up")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        location = geocode(args.city)
        weather = fetch_weather(location["latitude"], location["longitude"])
        current = weather.get("current_weather", {})
    except (ValueError, urllib.error.URLError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    name = location.get("name", args.city)
    country = location.get("country", "")
    admin1 = location.get("admin1", "")
    place = ", ".join(part for part in [name, admin1, country] if part)

    temperature = current.get("temperature")
    windspeed = current.get("windspeed")
    winddirection = current.get("winddirection")
    time = current.get("time")

    print(f"Weather for {place} at {time}:")
    print(f"  Temperature: {temperature}°C")
    print(f"  Wind: {windspeed} km/h from {winddirection}°")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
