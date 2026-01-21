import streamlit as st
import pandas as pd
from sqlalchemy import text
from utils.db import get_engine

st.title("📊 SQL Analytics Dashboard")

engine = get_engine()

# -------------------- LOAD DATA --------------------
@st.cache_data(ttl=120)
def load_matches():
    query = "SELECT * FROM matches ORDER BY created_at DESC"
    return pd.read_sql(query, engine)

try:
    df = load_matches()
except Exception as e:
    st.error(f"Database connection failed ❌\n\n{e}")
    st.stop()

if df.empty:
    st.warning("No match data found in MySQL. Go to Live Matches page and click **Save to MySQL**.")
    st.stop()

# -------------------- FILTERS --------------------
st.subheader("🔎 Filters")

col1, col2, col3 = st.columns(3)

with col1:
    series_filter = st.selectbox(
        "Series",
        options=["All"] + sorted(df["series_name"].dropna().unique().tolist()),
        index=0
    )

with col2:
    team_filter = st.selectbox(
        "Team",
        options=["All"] + sorted(pd.unique(df[["team1", "team2"]].values.ravel("K")).tolist()),
        index=0
    )

with col3:
    search_text = st.text_input("Search (team / venue / series)", placeholder="Eg: India, IPL, Chennai...")

filtered = df.copy()

if series_filter != "All":
    filtered = filtered[filtered["series_name"] == series_filter]

if team_filter != "All":
    filtered = filtered[(filtered["team1"] == team_filter) | (filtered["team2"] == team_filter)]

if search_text.strip():
    s = search_text.lower()
    filtered = filtered[
        filtered["series_name"].fillna("").str.lower().str.contains(s)
        | filtered["team1"].fillna("").str.lower().str.contains(s)
        | filtered["team2"].fillna("").str.lower().str.contains(s)
        | filtered["venue"].fillna("").str.lower().str.contains(s)
        | filtered["city"].fillna("").str.lower().str.contains(s)
    ]

st.divider()

# -------------------- METRICS --------------------
st.subheader("📌 Summary")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Rows Saved", len(df))
c2.metric("Filtered Rows", len(filtered))
c3.metric("Unique Series", df["series_name"].nunique())
c4.metric("Unique Venues", df["venue"].nunique())

st.divider()

# -------------------- TOP TEAMS --------------------
st.subheader("🏆 Top Teams (Most Matches Appeared)")

teams = pd.concat([filtered["team1"], filtered["team2"]], ignore_index=True)
team_counts = teams.value_counts().reset_index()
team_counts.columns = ["Team", "Matches"]

st.dataframe(team_counts.head(15), use_container_width=True, hide_index=True)

st.divider()

# -------------------- TOP VENUES --------------------
st.subheader("🏟️ Top Venues")

venue_counts = (
    filtered["venue"]
    .fillna("Unknown")
    .value_counts()
    .reset_index()
)

venue_counts.columns = ["Venue", "Matches"]
st.dataframe(venue_counts.head(15), use_container_width=True, hide_index=True)

st.divider()

# -------------------- TOP SERIES --------------------
st.subheader("📌 Matches by Series")

series_counts = (
    filtered["series_name"]
    .fillna("Unknown")
    .value_counts()
    .reset_index()
)

series_counts.columns = ["Series", "Matches"]
st.dataframe(series_counts.head(20), use_container_width=True, hide_index=True)

st.divider()

# -------------------- RECENT ROWS TABLE --------------------
st.subheader("🕒 Recently Saved Matches")

show_cols = ["match_id", "series_name", "match_desc", "team1", "team2", "venue", "city", "created_at"]
st.dataframe(filtered[show_cols].head(50), use_container_width=True, hide_index=True)

# -------------------- CLEAR CACHE BUTTON --------------------
if st.button("🔄 Reload from DB", use_container_width=True):
    st.cache_data.clear()
    st.rerun()
