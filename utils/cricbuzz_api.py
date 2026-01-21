import os
import requests
from dotenv import load_dotenv

load_dotenv()

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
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
            raise CricbuzzAPIError("Too many requests (429). Wait 1 minute and retry.")

        if r.status_code != 200:
            raise CricbuzzAPIError(f"API Error {r.status_code}: {r.text[:200]}")

        return r.json()

    except requests.exceptions.Timeout:
        raise CricbuzzAPIError("Request timeout. Please retry.")
    except requests.exceptions.RequestException as e:
        raise CricbuzzAPIError(f"Request failed: {str(e)}")


# -------------------- LIVE MATCHES --------------------
def get_live_matches():
    url = f"https://{RAPIDAPI_HOST}/matches/v1/live"
    data = _get(url)

    matches = []
    type_matches = data.get("typeMatches", [])

    for tm in type_matches:
        series_matches = tm.get("seriesMatches", [])
        for sm in series_matches:
            series_ad_wrapper = sm.get("seriesAdWrapper")
            if not series_ad_wrapper:
                continue

            match_list = series_ad_wrapper.get("matches", [])
            if match_list:
                matches.extend(match_list)

    return matches


# -------------------- SCORECARD --------------------
def get_match_scorecard(match_id: int):
    url = f"https://{RAPIDAPI_HOST}/mcenter/v1/{match_id}/scard"
    return _get(url)


# -------------------- OPTIONAL: MATCH INFO --------------------
def get_match_info(match_id: int):
    """
    Some matches return additional info here (not always needed).
    """
    url = f"https://{RAPIDAPI_HOST}/mcenter/v1/{match_id}"
    return _get(url)


# -------------------- OPTIONAL: COMMENTARY --------------------
def get_match_commentary(match_id: int):
    """
    Commentary endpoint (if supported in your RapidAPI plan).
    """
    url = f"https://{RAPIDAPI_HOST}/mcenter/v1/{match_id}/comm"
    return _get(url)

print("RAPIDAPI_KEY:", RAPIDAPI_KEY)
print("RAPIDAPI_HOST:", RAPIDAPI_HOST)

# -------------------- PLAYERS (YOUR API VERSION) --------------------

def get_trending_players():
    url = f"https://{RAPIDAPI_HOST}/stats/v1/player/trending"
    return _get(url)


def get_player_info(player_id: int):
    url = f"https://{RAPIDAPI_HOST}/stats/v1/player/{player_id}"
    return _get(url)


# Optional: keep this debug helper
def test_endpoint(path: str, params=None):
    url = f"https://{RAPIDAPI_HOST}/{path.lstrip('/')}"
    return _get(url, params=params)


def get_player_batting(player_id: int):
    url = f"https://{RAPIDAPI_HOST}/stats/v1/player/{player_id}/batting"
    return _get(url)


def get_player_bowling(player_id: int):
    url = f"https://{RAPIDAPI_HOST}/stats/v1/player/{player_id}/bowling"
    return _get(url)


def get_international_schedule():
    url = f"https://{RAPIDAPI_HOST}/schedule/v1/international"
    return _get(url)
