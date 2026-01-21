import streamlit as st
import pandas as pd
from sqlalchemy import text
from utils.db import get_engine

st.title("🛠 CRUD - Players Database")

engine = get_engine()

@st.cache_data(ttl=60)
def load_players():
    return pd.read_sql("SELECT * FROM players ORDER BY created_at DESC", engine)

def reload_db():
    st.cache_data.clear()
    st.rerun()

# -------------------- VIEW --------------------
st.subheader("📌 View Players")

try:
    df = load_players()
except Exception as e:
    st.error(f"Database connection failed ❌\n\n{e}")
    st.stop()

if df.empty:
    st.warning("No players saved yet. Go to Players page → Save Player to MySQL.")
    st.stop()

search = st.text_input("🔍 Search (name / country / role / team)", placeholder="Eg: India, Batsman, Kohli...")

filtered = df.copy()
if search.strip():
    s = search.lower()
    filtered = filtered[
        filtered["name"].fillna("").str.lower().str.contains(s)
        | filtered["country"].fillna("").str.lower().str.contains(s)
        | filtered["role"].fillna("").str.lower().str.contains(s)
        | filtered["team_name"].fillna("").str.lower().str.contains(s)
    ]

st.dataframe(filtered, use_container_width=True, hide_index=True)

st.divider()

# -------------------- INSERT --------------------
st.subheader("➕ Insert Player Manually")

with st.form("insert_player_form"):
    col1, col2, col3 = st.columns(3)

    with col1:
        player_id = st.text_input("Player ID (unique)")
        name = st.text_input("Name")
        team_name = st.text_input("Team Name")

    with col2:
        country = st.text_input("Country")
        role = st.text_input("Role")

    with col3:
        bat_style = st.text_input("Batting Style")
        bowl_style = st.text_input("Bowling Style")
        dob = st.text_input("DOB")

    submit = st.form_submit_button("✅ Insert Player", use_container_width=True)

    if submit:
        try:
            with engine.begin() as conn:
                conn.execute(
                    text("""
                        INSERT INTO players
                        (player_id, name, team_name, country, role, bat_style, bowl_style, dob)
                        VALUES (:player_id, :name, :team_name, :country, :role, :bat_style, :bowl_style, :dob)
                    """),
                    {
                        "player_id": int(player_id),
                        "name": name,
                        "team_name": team_name,
                        "country": country,
                        "role": role,
                        "bat_style": bat_style,
                        "bowl_style": bowl_style,
                        "dob": dob,
                    }
                )
            st.success("Inserted successfully ✅")
            reload_db()
        except Exception as e:
            st.error(f"Insert failed ❌ {e}")

st.divider()

# -------------------- UPDATE --------------------
st.subheader("✏️ Update Player")

player_ids = df["player_id"].dropna().astype(int).tolist()
selected_update_id = st.selectbox("Select Player ID to Update", player_ids)

row = df[df["player_id"] == selected_update_id].iloc[0]

with st.form("update_player_form"):
    col1, col2 = st.columns(2)

    with col1:
        new_name = st.text_input("Name", value=row["name"] or "")
        new_team = st.text_input("Team Name", value=row["team_name"] or "")
        new_country = st.text_input("Country", value=row["country"] or "")

    with col2:
        new_role = st.text_input("Role", value=row["role"] or "")
        new_bat = st.text_input("Batting Style", value=row["bat_style"] or "")
        new_bowl = st.text_input("Bowling Style", value=row["bowl_style"] or "")
        new_dob = st.text_input("DOB", value=row["dob"] or "")

    update_btn = st.form_submit_button("💾 Save Changes", use_container_width=True)

    if update_btn:
        try:
            with engine.begin() as conn:
                conn.execute(
                    text("""
                        UPDATE players
                        SET name=:name,
                            team_name=:team_name,
                            country=:country,
                            role=:role,
                            bat_style=:bat_style,
                            bowl_style=:bowl_style,
                            dob=:dob
                        WHERE player_id=:player_id
                    """),
                    {
                        "name": new_name,
                        "team_name": new_team,
                        "country": new_country,
                        "role": new_role,
                        "bat_style": new_bat,
                        "bowl_style": new_bowl,
                        "dob": new_dob,
                        "player_id": int(selected_update_id),
                    }
                )
            st.success("Updated successfully ✅")
            reload_db()
        except Exception as e:
            st.error(f"Update failed ❌ {e}")

st.divider()

# -------------------- DELETE --------------------
st.subheader("🗑 Delete Player")

selected_delete_id = st.selectbox("Select Player ID to Delete", player_ids, key="delete_player_select")

colA, colB = st.columns([1, 2])

with colA:
    if st.button("❌ Delete Player", use_container_width=True):
        try:
            with engine.begin() as conn:
                conn.execute(
                    text("DELETE FROM players WHERE player_id=:player_id"),
                    {"player_id": int(selected_delete_id)}
                )
            st.success("Deleted successfully ✅")
            reload_db()
        except Exception as e:
            st.error(f"Delete failed ❌ {e}")

with colB:
    st.warning("⚠️ Delete is permanent. Be careful.")
