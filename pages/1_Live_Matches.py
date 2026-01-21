import streamlit as st
import pandas as pd
from utils.cricbuzz_api import get_live_matches, get_match_scorecard, CricbuzzAPIError
from utils.helpers import save_matches_to_db

st.title("🏏 Live Matches")

# -------------------- CACHE FUNCTION --------------------
@st.cache_data(ttl=30)
def fetch_matches():
    return get_live_matches()

# -------------------- TOP CONTROLS --------------------
colA, colB, colC = st.columns([1, 1, 2])

with colA:
    if st.button("🔄 Refresh Now", use_container_width=True, key="refresh_btn"):
        st.cache_data.clear()
        st.rerun()

with colB:
    auto_refresh = st.toggle("Auto Refresh (30s)", value=False, key="auto_refresh_toggle")

with colC:
    search_text = st.text_input(
        "🔍 Search team / series",
        placeholder="Eg: India, AUS, IPL...",
        key="search_box"
    )

# Auto refresh every 30 sec
if auto_refresh:
    st.caption("Auto refresh enabled (updates every 30 seconds)")
    st.cache_data.clear()

# -------------------- FETCH DATA --------------------
try:
    matches = fetch_matches()
except CricbuzzAPIError as e:
    st.error(str(e))
    st.stop()

if not matches:
    st.warning("No live matches found right now.")
    st.stop()

# -------------------- CLEAN DATA --------------------
rows = []
for m in matches:
    info = m.get("matchInfo", {})
    match_id = info.get("matchId")

    team1 = info.get("team1", {}).get("teamName", "Team 1")
    team2 = info.get("team2", {}).get("teamName", "Team 2")

    venue = info.get("venueInfo", {}).get("ground", "N/A")
    city = info.get("venueInfo", {}).get("city", "")

    match_desc = info.get("matchDesc", "")
    series = info.get("seriesName", "")

    rows.append({
        "Match ID": match_id,
        "Series": series,
        "Match": match_desc,
        "Teams": f"{team1} vs {team2}",
        "Venue": f"{venue}, {city}".strip(", "),
    })

df = pd.DataFrame(rows)

# -------------------- SEARCH FILTER --------------------
if search_text.strip():
    search_text_lower = search_text.lower()
    df = df[
        df["Teams"].str.lower().str.contains(search_text_lower, na=False)
        | df["Series"].str.lower().str.contains(search_text_lower, na=False)
    ]

# -------------------- DISPLAY TABLE --------------------
st.subheader("📌 Live Match List")
st.dataframe(df, use_container_width=True, hide_index=True)

# -------------------- SAVE TO MYSQL --------------------
st.subheader("💾 Save to MySQL")

if df.empty:
    st.info("No matches available to save.")
else:
    if st.button("💾 Save Displayed Matches to MySQL", use_container_width=True, key="save_matches_btn"):
        try:
            df_save = df.copy()

            # Split Teams
            df_save["team1"] = df_save["Teams"].apply(lambda x: x.split(" vs ")[0] if " vs " in x else x)
            df_save["team2"] = df_save["Teams"].apply(lambda x: x.split(" vs ")[1] if " vs " in x else "")

            # Split Venue
            df_save["venue"] = df_save["Venue"].apply(lambda x: x.split(",")[0].strip() if x else "")
            df_save["city"] = df_save["Venue"].apply(lambda x: x.split(",")[1].strip() if "," in x else "")

            # Rename columns to DB schema
            df_save = df_save.rename(columns={
                "Match ID": "match_id",
                "Series": "series_name",
                "Match": "match_desc",
            })

            df_save = df_save[["match_id", "series_name", "match_desc", "team1", "team2", "venue", "city"]]

            inserted = save_matches_to_db(df_save)

            st.success(f"Saved successfully ✅ Inserted: {inserted} rows")

        except Exception as e:
            st.error(f"DB Save failed ❌ {e}")

st.divider()

# -------------------- SCORECARD FILTER TOGGLE --------------------
show_only_scorecard = st.toggle(
    "✅ Show only scorecard available matches",
    value=True,
    key="scorecard_filter_toggle"
)

# -------------------- DROPDOWN SCORECARD --------------------
st.subheader("🎯 Select a Match to View Scorecard")

if df.empty:
    st.warning("No matches found for your search.")
    st.stop()

match_options = {
    f"{row['Teams']} | {row['Match']} | {row['Series']}": int(row["Match ID"])
    for _, row in df.iterrows()
}

# Filter matches that have scorecard
if show_only_scorecard:
    filtered_options = {}

    with st.spinner("Checking scorecard availability..."):
        for label, mid in match_options.items():
            try:
                sc = get_match_scorecard(mid)
                if sc.get("scoreCard"):
                    filtered_options[label] = mid
            except:
                pass

    match_options = filtered_options

    if not match_options:
        st.warning("No matches currently have scorecard data available. Try again later.")
        st.stop()

selected_label = st.selectbox("Choose Match", list(match_options.keys()), key="match_selectbox")
selected_match_id = match_options[selected_label]

col1, col2 = st.columns([1, 2])

with col1:
    if st.button("📌 Open Scorecard", use_container_width=True, key="open_scorecard_btn"):
        st.session_state["selected_match_id"] = int(selected_match_id)
        st.success("Match selected! Now open the **Scorecard** page from sidebar ✅")

with col2:
    st.info(f"Selected Match ID: {selected_match_id}")
