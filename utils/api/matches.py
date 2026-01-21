from utils.api_core import _get, RAPIDAPI_HOST


def get_live_matches():
    url = f"https://{RAPIDAPI_HOST}/matches/v1/live"
    return _get(url)


def get_match_scorecard(match_id: int):
    url = f"https://{RAPIDAPI_HOST}/mcenter/v1/{match_id}/scard"
    return _get(url)
