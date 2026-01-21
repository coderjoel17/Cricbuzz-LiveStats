import streamlit as st
import pandas as pd
from utils.cricbuzz_api import get_international_schedule, CricbuzzAPIError

st.title("📅 International Schedule")

@st.cache_data(ttl=300)
def fetch_schedule():
    return get_international_schedule()

try:
    data = fetch_schedule()
except CricbuzzAPIError as e:
    st.error(str(e))
    st.stop()

match_list = data.get("matchScheduleMap", []) or []
rows = []

def parse_match(match_info, date):
    """match_info must be a dict here."""
    if not isinstance(match_info, dict):
        return

    series_name = match_info.get("seriesName", "")
    match_desc = match_info.get("matchDesc", "")
    match_id = match_info.get("matchId", "")

    team1 = match_info.get("team1", {}).get("teamName", "")
    team2 = match_info.get("team2", {}).get("teamName", "")

    venue = match_info.get("venueInfo", {}).get("ground", "")
    city = match_info.get("venueInfo", {}).get("city", "")

    rows.append({
        "Date": date,
        "Match ID": match_id,
        "Series": series_name,
        "Match": match_desc,
        "Teams": f"{team1} vs {team2}",
        "Venue": f"{venue}, {city}".strip(", "),
    })

for item in match_list:
    schedule_ad = item.get("scheduleAdWrapper")
    if not schedule_ad:
        continue

    date = schedule_ad.get("date", "N/A")
    match_schedule_list = schedule_ad.get("matchScheduleList", [])

    for entry in match_schedule_list:

        # entry may be dict OR list
        if isinstance(entry, dict):
            entry_items = [entry]
        elif isinstance(entry, list):
            entry_items = entry
        else:
            continue

        for m in entry_items:
            if not isinstance(m, dict):
                continue

            match_info = m.get("matchInfo")

            # ✅ matchInfo can be dict OR list
            if isinstance(match_info, dict):
                parse_match(match_info, date)

            elif isinstance(match_info, list):
                for mi in match_info:
                    parse_match(mi, date)

            else:
                # Sometimes match data may be directly inside `m`
                parse_match(m, date)

if not rows:
    st.warning("No schedule data found.")
    st.stop()

df = pd.DataFrame(rows)

st.subheader("📌 International Matches")
st.dataframe(df, use_container_width=True, hide_index=True)
