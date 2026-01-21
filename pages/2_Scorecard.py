import streamlit as st
import pandas as pd
from utils.cricbuzz_api import get_match_scorecard, CricbuzzAPIError

st.title("📋 Match Scorecard")

match_id = st.session_state.get("selected_match_id")

if not match_id:
    st.warning("No match selected yet ❌\n\nGo to **Live Matches** page → select match → click **Open Scorecard**.")
    st.stop()

# -------------------- TOP CONTROLS --------------------
colA, colB = st.columns([1, 3])

with colA:
    if st.button("🔄 Refresh Scorecard", use_container_width=True, key="refresh_scorecard_btn"):
        st.cache_data.clear()
        st.rerun()

with colB:
    st.caption(f"Selected Match ID: {match_id}")

# -------------------- FETCH SCORECARD --------------------
@st.cache_data(ttl=20)
def fetch_scorecard(mid):
    return get_match_scorecard(mid)

try:
    data = fetch_scorecard(match_id)
except CricbuzzAPIError as e:
    st.error(str(e))
    st.stop()

# -------------------- MATCH HEADER --------------------
match_header = data.get("matchHeader", {})

series_name = match_header.get("seriesName", "Series")
match_desc = match_header.get("matchDescription", "Match")
status = match_header.get("status", "Status not available")

team1 = match_header.get("team1", {}).get("name", "Team 1")
team2 = match_header.get("team2", {}).get("name", "Team 2")

venue = match_header.get("venue", {}).get("name", "Venue N/A")
city = match_header.get("venue", {}).get("city", "")
country = match_header.get("venue", {}).get("country", "")

st.subheader(f"🏏 {series_name}")
st.write(f"**{match_desc}**")
st.info(status)

# -------------------- TOP SCORE SUMMARY (if available) --------------------
score_details = match_header.get("matchScoreDetails", {})
innings_score_list = score_details.get("inningsScoreList", [])

if innings_score_list:
    st.subheader("📌 Score Summary")

    # Build summary rows
    summary_rows = []
    for inn in innings_score_list:
        summary_rows.append({
            "Team": inn.get("batTeamName", ""),
            "Score": f"{inn.get('score', 0)}/{inn.get('wickets', 0)}",
            "Overs": inn.get("overs", 0)
        })

    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

st.divider()

# -------------------- MATCH INFO TABLE --------------------
info_rows = [
    {"Field": "Teams", "Value": f"{team1} vs {team2}"},
    {"Field": "Venue", "Value": f"{venue}, {city}, {country}".strip(", ")},
]
st.dataframe(pd.DataFrame(info_rows), use_container_width=True, hide_index=True)

st.divider()

# -------------------- SCORECARD --------------------
score_card = data.get("scoreCard", [])

if not score_card:
    st.warning("Scorecard not available yet (match may not have started or API doesn’t provide it for this match).")

    fallback = []
    for k in ["matchId", "matchType", "complete", "state", "status"]:
        if k in match_header:
            fallback.append({"Key": k, "Value": match_header.get(k)})

    if fallback:
        st.subheader("📌 Available Match Details")
        st.dataframe(pd.DataFrame(fallback), use_container_width=True, hide_index=True)

    st.stop()

# -------------------- INNINGS TABS --------------------
tab_labels = []
for i, inning in enumerate(score_card, start=1):
    bat_team = inning.get("batTeamDetails", {}).get("batTeamName", f"Innings {i}")
    tab_labels.append(f"{bat_team} (Innings {i})")

tabs = st.tabs(tab_labels)

for idx, inning in enumerate(score_card):
    with tabs[idx]:
        bat_team = inning.get("batTeamDetails", {}).get("batTeamName", "Batting Team")
        score_details = inning.get("scoreDetails", {})

        runs = score_details.get("runs", 0)
        wkts = score_details.get("wickets", 0)
        overs = score_details.get("overs", 0)

        col1, col2, col3 = st.columns(3)
        col1.metric("Runs", runs)
        col2.metric("Wickets", wkts)
        col3.metric("Overs", overs)

        st.markdown(f"### 🟦 {bat_team} — **{runs}/{wkts}** ({overs} ov)")
        st.divider()

        # Sub-tabs inside innings
        tab_bat, tab_bowl = st.tabs(["🏏 Batting", "🎯 Bowling"])

        # -------------------- BATSMEN --------------------
        with tab_bat:
            batsmen_data = inning.get("batTeamDetails", {}).get("batsmenData", {})
            bat_rows = []

            for _, b in batsmen_data.items():
                bat_rows.append({
                    "Batsman": b.get("batName", ""),
                    "Runs": b.get("runs", 0),
                    "Balls": b.get("balls", 0),
                    "4s": b.get("fours", 0),
                    "6s": b.get("sixes", 0),
                    "SR": b.get("strikeRate", 0),
                    "Out": b.get("outDesc", ""),
                })

            if bat_rows:
                st.dataframe(pd.DataFrame(bat_rows), use_container_width=True, hide_index=True)
            else:
                st.warning("Batting data not available.")

        # -------------------- BOWLERS --------------------
        with tab_bowl:
            bowlers_data = inning.get("bowlTeamDetails", {}).get("bowlersData", {})
            bowl_rows = []

            for _, bw in bowlers_data.items():
                bowl_rows.append({
                    "Bowler": bw.get("bowlName", ""),
                    "Overs": bw.get("overs", 0),
                    "Maidens": bw.get("maidens", 0),
                    "Runs": bw.get("runs", 0),
                    "Wickets": bw.get("wickets", 0),
                    "Economy": bw.get("economy", 0),
                })

            if bowl_rows:
                st.dataframe(pd.DataFrame(bowl_rows), use_container_width=True, hide_index=True)
            else:
                st.warning("Bowling data not available.")
