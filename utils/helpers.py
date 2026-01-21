import pandas as pd
from sqlalchemy import text
from utils.db import get_engine


def save_matches_to_db(df: pd.DataFrame) -> int:
    """
    Inserts matches into MySQL safely (avoids duplicate match_id crashes).
    Returns number of rows inserted.
    """
    engine = get_engine()
    inserted = 0

    with engine.begin() as conn:
        for _, row in df.iterrows():
            try:
                conn.execute(
                    text("""
                        INSERT IGNORE INTO matches
                        (match_id, series_name, match_desc, team1, team2, venue, city)
                        VALUES (:match_id, :series_name, :match_desc, :team1, :team2, :venue, :city)
                    """),
                    {
                        "match_id": int(row["match_id"]),
                        "series_name": row["series_name"],
                        "match_desc": row["match_desc"],
                        "team1": row["team1"],
                        "team2": row["team2"],
                        "venue": row["venue"],
                        "city": row["city"],
                    }
                )
                inserted += 1
            except:
                pass

    return inserted


def save_player_to_db(player_id: int, info: dict, team_name: str = "") -> bool:
    """
    Inserts player profile into MySQL safely (avoids duplicate player_id crashes).
    Returns True if inserted successfully.
    """
    engine = get_engine()

    try:
        with engine.begin() as conn:
            conn.execute(
                text("""
                    INSERT IGNORE INTO players
                    (player_id, name, team_name, country, role, bat_style, bowl_style, dob)
                    VALUES (:player_id, :name, :team_name, :country, :role, :bat_style, :bowl_style, :dob)
                """),
                {
                    "player_id": int(player_id),
                    "name": info.get("name", ""),
                    "team_name": team_name,
                    "country": info.get("country", ""),
                    "role": info.get("role", ""),
                    "bat_style": info.get("bat", ""),
                    "bowl_style": info.get("bowl", ""),
                    "dob": info.get("dob", ""),
                }
            )
        return True
    except Exception:
        return False
