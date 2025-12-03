import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import math

st.set_page_config(page_title="2025 College Football Resume Rankings", layout="wide")

df = pd.read_csv("cfb_resume.csv")


#Espn Logos
team_logos = {
    "Ohio State Buckeyes": "https://a.espncdn.com/i/teamlogos/ncaa/500/194.png",
    "Indiana Hoosiers": "https://a.espncdn.com/i/teamlogos/ncaa/500/84.png",
    "BYU Cougars": "https://a.espncdn.com/i/teamlogos/ncaa/500/252.png",
    "Texas Tech Red Raiders": "https://a.espncdn.com/i/teamlogos/ncaa/500/2641.png",
    "Georgia Bulldogs": "https://a.espncdn.com/i/teamlogos/ncaa/500/61.png",
    "Oregon Ducks": "https://a.espncdn.com/i/teamlogos/ncaa/500/2483.png",
    "Oklahoma Sooners": "https://a.espncdn.com/i/teamlogos/ncaa/500/201.png",
    "Alabama Crimson Tide": "https://a.espncdn.com/i/teamlogos/ncaa/500/333.png",
    "Texas A&M Aggies": "https://a.espncdn.com/i/teamlogos/ncaa/500/245.png",
    "Notre Dame Fighting Irish": "https://a.espncdn.com/i/teamlogos/ncaa/500/87.png",
    "North Texas Mean Green": "https://a.espncdn.com/i/teamlogos/ncaa/500/249.png",
    "Ole Miss Rebels": "https://a.espncdn.com/i/teamlogos/ncaa/500/145.png",
    "James Madison Dukes": "https://a.espncdn.com/i/teamlogos/ncaa/500/256.png",
    "Miami Hurricanes": "https://a.espncdn.com/i/teamlogos/ncaa/500/2390.png",
    "South Florida Bulls": "https://a.espncdn.com/i/teamlogos/ncaa/500/58.png",
    "Michigan Wolverines": "https://a.espncdn.com/i/teamlogos/ncaa/500/130.png",
    "Tulane Green Wave": "https://a.espncdn.com/i/teamlogos/ncaa/500/2655.png",
    "Texas Longhorns": "https://a.espncdn.com/i/teamlogos/ncaa/500/251.png",
    "Utah Utes": "https://a.espncdn.com/i/teamlogos/ncaa/500/254.png",
    "Virginia Cavaliers": "https://a.espncdn.com/i/teamlogos/ncaa/500/258.png",
    "Vanderbilt Commodores": "https://a.espncdn.com/i/teamlogos/ncaa/500/238.png",
    "USC Trojans": "https://a.espncdn.com/i/teamlogos/ncaa/500/30.png",
    "Arizona Wildcats": "https://a.espncdn.com/i/teamlogos/ncaa/500/12.png",
    "Navy Midshipmen": "https://a.espncdn.com/i/teamlogos/ncaa/500/2426.png",
    "Louisville Cardinals": "https://a.espncdn.com/i/teamlogos/ncaa/500/97.png",
}

#CFB Committee Ranks
official_rankings = {
    "Ohio State Buckeyes": 1,
    "Indiana Hoosiers": 2,
    "Georgia Bulldogs": 3,
    "Texas Tech Red Raiders": 4,
    "Oregon Ducks": 5,
    "Ole Miss Rebels": 6,
    "Texas A&M Aggies": 7,
    "Oklahoma Sooners": 8,
    "Alabama Crimson Tide": 9,
    "Notre Dame Fighting Irish": 10,
    "BYU Cougars": 11,
    "Miami Hurricanes": 12,
    "Texas Longhorns": 13,
    "Vanderbilt Commodores": 14,
    "Utah Utes": 15,
    "Southern California Trojans": 16,
    "Virginia Cavaliers": 17,
    "Arizona Wildcats": 18,
    "Michigan Wolverines": 19,
    "Tulane Green Wave": 20,
    "Houston Cougars": 21,
    "Georgia Tech Yellow Jackets": 22,
    "Iowa Hawkeyes": 23,
    "North Texas Mean Green": 24,
    "James Madison Dukes": 25,
}

#Model Rankings
ranked = df.sort_values("resume_score", ascending=False).reset_index(drop=True)
ranked["Model Rank"] = ranked.index + 1
ranked["Official Rank"] = ranked["team"].map(official_rankings)
ranked["Logo"] = ranked["team"].map(team_logos)

#Difference Calculations
def get_delta(row):
    if math.isnan(row["Official Rank"]):
        return "new to list"
    diff = int(row["Official Rank"] - row["Model Rank"])
    return f"+{diff}" if diff > 0 else str(diff)

ranked["Δ"] = ranked.apply(get_delta, axis=1)

#Matchup Predictions
def game_prediction(teamA, teamB, location, ratings_df):
    a = ratings_df.loc[ratings_df.team == teamA, "resume_score"].values[0]
    b = ratings_df.loc[ratings_df.team == teamB, "resume_score"].values[0]

    if location == "Home (Team A)":
        site = 2.5
    elif location == "Home (Team B)":
        site = -2.5
    else:
        site = 0

    expected_margin = (a - b) + site
    prob = 1 / (1 + 10 ** (-expected_margin / 13.5))
    return expected_margin, prob


#Display
st.title("2025 Objective College Football Resume Rankings")

#Top 25
st.header("Model Top 25 Rankings")

top25 = ranked.head(25)

for _, row in top25.iterrows():
    c1, c2, c3 = st.columns([1, 1, 6])
    c1.write(f"### {row['Model Rank']}")
    
    if isinstance(row["Logo"], str) and row["Logo"].strip() != "":
        c2.image(row["Logo"], width=40)
    else:
        c2.write("")
    
    c3.write(f"### {row['team']}")

#Bar Chart
st.subheader("Objective Resume Score (Top 25)")
fig, ax = plt.subplots(figsize=(10, 12))
ax.barh(top25["team"], top25["resume_score"], color="royalblue")
ax.invert_yaxis()
ax.set_xlabel("Resume Score")
ax.set_title("Objective Resume Score (Top 25)")
st.pyplot(fig)

#Comparison Table
st.header("Model vs Official Rankings (with movement)")

comparison_table = top25[["team", "Model Rank", "Official Rank", "Δ"]]
st.dataframe(comparison_table, use_container_width=True)

#Team Lookup
st.header("Team Detail Lookup")
team_select = st.selectbox("Select a team:", ranked["team"])
st.dataframe(ranked[ranked["team"] == team_select])


#Matchup Predictor
st.header("Matchup Predictor")

teamA = st.selectbox("Select Team A:", ranked["team"], index=0)
teamB = st.selectbox("Select Team B:", ranked["team"])

location = st.radio("Game Location:", ["Neutral", "Home (Team A)", "Home (Team B)"])

if teamA == teamB:
    st.warning("Choose two different teams.")
else:
    margin, prob = game_prediction(teamA, teamB, location, ranked)

    st.subheader("Prediction Results")
    st.write(f"**Expected Margin (Team A):** {margin:.2f} points")
    st.write(f"**Win Probability (Team A):** {prob:.1%}")

    if margin > 0:
        st.success(f"Model favors **{teamA}** by {abs(margin):.1f} points.")
    else:
        st.error(f"Model favors **{teamB}** by {abs(margin):.1f} points.")
