import streamlit as st
from utils.cricbuzz_api import test_endpoint, CricbuzzAPIError

st.title("🧪 Test Player Batting/Bowling Endpoints")

player_id = st.number_input("Enter Player ID", value=10420, step=1)

paths_to_test = [
    f"stats/v1/player/{player_id}/batting",
    f"stats/v1/player/{player_id}/bowling",
    f"stats/v1/player/{player_id}/career",
    f"stats/v1/player/{player_id}/info",
    f"stats/v1/player/{player_id}/stats",
]

for path in paths_to_test:
    st.write(f"### Testing: /{path}")
    try:
        res = test_endpoint(path)
        st.success("✅ WORKING ENDPOINT")
        st.json(res)
    except CricbuzzAPIError as e:
        st.error(f"❌ {e}")
