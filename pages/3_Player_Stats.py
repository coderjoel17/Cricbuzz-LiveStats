import streamlit as st
import pandas as pd
from utils.cricbuzz_api import (
    get_trending_players,
    get_player_info,
    get_player_batting,
    get_player_bowling,
    CricbuzzAPIError
)
from utils.helpers import save_player_to_db


st.title("👤 Players (Trending)")

# -------------------- HELPERS --------------------
def stats_to_dataframe(stats_json):
    """
    Converts Cricbuzz stats format:
    headers = ["ROWHEADER", "Test", "ODI", ...]
    values = [{"values": ["Matches","10","20"...]}, ...]
    into a clean DataFrame.
    """
    headers = stats_json.get("headers", [])
    values = stats_json.get("values", [])

    if not headers or not values:
        return pd.DataFrame()

    col_headers = headers[1:]  # skip "ROWHEADER"
    rows = []

    for row in values:
        row_vals = row.get("values", [])
        if not row_vals:
            continue

        stat_name = row_vals[0]
        numbers = row_vals[1:]

        row_dict = {"Stat": stat_name}
        for i, h in enumerate(col_headers):
            row_dict[h] = numbers[i] if i < len(numbers) else ""
        rows.append(row_dict)

    return pd.DataFrame(rows)

# -------------------- FETCH TRENDING --------------------
@st.cache_data(ttl=300)
def fetch_trending():
    return get_trending_players()

try:
    result = fetch_trending()
except CricbuzzAPIError as e:
    st.error(str(e))
    st.stop()

players = result.get("player", []) or []

if not players:
    st.warning("No trending players found.")
    st.stop()

# -------------------- DROPDOWN --------------------
options = {}
for p in players:
    pid = p.get("id")
    pname = p.get("name", "Unknown")
    team = p.get("teamName", "")
    label = f"{pname} ({team})" if team else pname

    if pid:
        options[label] = int(pid)

selected_label = st.selectbox("Select Player", list(options.keys()), key="player_select")
player_id = options[selected_label]

st.success(f"Selected Player ID: {player_id}")

# -------------------- FETCH PLAYER DETAILS --------------------
@st.cache_data(ttl=300)
def fetch_player_details(pid):
    info = get_player_info(pid)
    bat = get_player_batting(pid)
    bowl = get_player_bowling(pid)
    return info, bat, bowl

try:
    info, bat, bowl = fetch_player_details(player_id)
except CricbuzzAPIError as e:
    st.error(str(e))
    st.stop()

# -------------------- PROFILE --------------------
st.subheader("📌 Player Profile")

profile = {
    "Name": info.get("name", "N/A"),
    "Country": info.get("country", "N/A"),
    "Role": info.get("role", "N/A"),
    "Batting Style": info.get("bat", "N/A"),
    "Bowling Style": info.get("bowl", "N/A"),
    "DOB": info.get("dob", "N/A"),
}

st.dataframe(pd.DataFrame([profile]), use_container_width=True, hide_index=True)

st.divider()

# -------------------- BATTING + BOWLING TABS --------------------
tab1, tab2 = st.tabs(["🏏 Batting Stats", "🎯 Bowling Stats"])

with tab1:
    bat_df = stats_to_dataframe(bat)
    if not bat_df.empty:
        st.dataframe(bat_df, use_container_width=True, hide_index=True)
    else:
        st.warning("Batting stats not available.")

with tab2:
    bowl_df = stats_to_dataframe(bowl)
    if not bowl_df.empty:
        st.dataframe(bowl_df, use_container_width=True, hide_index=True)
    else:
        st.warning("Bowling stats not available.")


if st.button("💾 Save Player to MySQL", use_container_width=True):
    team_name = ""
    if "(" in selected_label and ")" in selected_label:
        team_name = selected_label.split("(")[-1].replace(")", "").strip()

    ok = save_player_to_db(player_id, info, team_name)

    if ok:
        st.success("Player saved into MySQL ✅")
    else:
        st.error("Failed to save player ❌ Check DB connection / table.")
