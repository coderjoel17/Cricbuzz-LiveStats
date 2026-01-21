import os
import requests
from dotenv import load_dotenv

load_dotenv()

RAPIDAPI_KEY = os.getenv("c99b532096mshe8bffc3d7c0d9e9p1caeb7jsnede0bfb7acfe")
RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST", "cricbuzz-cricket.p.rapidapi.com")


class CricbuzzAPIError(Exception):
    pass


def _headers():
    if not RAPIDAPI_KEY:
        raise CricbuzzAPIError("RapidAPI Key missing. Add RAPIDAPI_KEY in .env")
    if not RAPIDAPI_HOST:
        raise CricbuzzAPIError("RapidAPI Host missing. Add RAPIDAPI_HOST in .env")

    return {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST
    }


def _get(url, params=None):
    try:
        r = requests.get(url, headers=_headers(), params=params, timeout=20)

        if r.status_code == 429:
            raise CricbuzzAPIError("Too many requests (429). Wait and retry.")

        if r.status_code != 200:
            raise CricbuzzAPIError(f"API Error {r.status_code}: {r.text[:200]}")

        return r.json()

    except requests.exceptions.Timeout:
        raise CricbuzzAPIError("Request timeout. Please retry.")
    except requests.exceptions.RequestException as e:
        raise CricbuzzAPIError(f"Request failed: {str(e)}")
