
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Title
st.title("🏏 Cricket Player Performance Analyzer")

# Load Data
deliveries = pd.read_csv("C:/Users/Aman Singh/OneDrive/Desktop/Cricket performance/Data/deliveries.csv")
matches = pd.read_csv("C:/Users/Aman Singh/OneDrive/Desktop/Cricket performance/Data/matches.csv")
# Team names standardize 

matches["winner"] = matches["winner"].replace({
    "Royal Challengers Bengaluru": "Royal Challengers Bangalore",
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Rising Pune Supergiants": "Rising Pune Supergiant"
})

#  ommit teams with very less victory

winner_counts = matches["winner"].value_counts()

valid_teams = winner_counts[
    winner_counts >= 20
].index

matches = matches[
    matches["winner"].isin(valid_teams)
]

# Show Raw Data
if st.checkbox("Show Raw Data"):
    st.write(deliveries.head())

col1, col2, col3, col4 = st.columns(4)

col1.metric("Matches", matches["id"].nunique())
col2.metric("Players", deliveries["batter"].nunique())
col3.metric("Teams", matches["winner"].nunique())
col4.metric("Seasons", matches["season"].nunique())


# Top Batsmen
st.subheader("Top 10 Run Scorers")

top_batsmen = deliveries.groupby("batter")["batsman_runs"].sum().sort_values(ascending=False).head(10)

fig, ax = plt.subplots()
top_batsmen.plot(kind="bar", ax=ax)
plt.xticks(rotation=45)
st.pyplot(fig)

# Team Wins
st.subheader("Most Successful Teams")

team_wins = matches["winner"].value_counts().head(10)

fig2, ax2 = plt.subplots()
team_wins.plot(kind="bar", ax=ax2)
plt.xticks(rotation=45)
st.pyplot(fig2)
# Player Search
st.subheader("Player Performance")

players = sorted(deliveries["batter"].unique())
selected_player = st.selectbox("Select a Player", players)

player_data = deliveries[deliveries["batter"] == selected_player]

total_runs = player_data["batsman_runs"].sum()
balls_played = player_data[
player_data["extras_type"] != "wides"].shape[0]
if balls_played > 0:
    strike_rate = round((total_runs / balls_played) * 100, 2)
else:
    strike_rate = 0

col1, col2, col3 = st.columns(3)

col1.metric("Total Runs", total_runs)
col2.metric("Balls Played", balls_played)
col3.metric("Strike Rate", strike_rate)

# Compare Two Players
st.subheader("Compare Two Players")

player1 = st.selectbox("Select Player 1", players, key="p1")
player2 = st.selectbox("Select Player 2", players, key="p2")

p1 = deliveries[deliveries["batter"] == player1]
p2 = deliveries[deliveries["batter"] == player2]

p1_runs = p1["batsman_runs"].sum()
p2_runs = p2["batsman_runs"].sum()

compare_df = pd.DataFrame({
    "Player": [player1, player2],
    "Runs": [p1_runs, p2_runs]
})

fig3, ax3 = plt.subplots()
ax3.bar(compare_df["Player"], compare_df["Runs"])
plt.xticks(rotation=45)
plt.title("Player Comparison")
st.pyplot(fig3)
# Boundaries Stats
fours = player_data[player_data["batsman_runs"] == 4].shape[0]
sixes = player_data[player_data["batsman_runs"] == 6].shape[0]

boundary_runs = (fours * 4) + (sixes * 6)

if total_runs > 0:
    boundary_percent = round((boundary_runs / total_runs) * 100, 2)
else:
    boundary_percent = 0

st.subheader("Boundary Stats")

col4, col5, col6 = st.columns(3)
col4.metric("Fours", fours)
col5.metric("Sixes", sixes)
col6.metric("Boundary %", f"{boundary_percent}%")
# Bowler Performance

st.subheader("Bowler Performance")

bowlers = sorted(deliveries["bowler"].dropna().unique())

selected_bowler = st.selectbox(
    "Select a Bowler",
    bowlers
)

bowler_data = deliveries[
    deliveries["bowler"] == selected_bowler
]

wickets = bowler_data[
    bowler_data["dismissal_kind"].notna() &
    (bowler_data["dismissal_kind"] != "run out")
].shape[0]

balls_bowled = bowler_data[
    ~bowler_data["extras_type"].isin(["wides", "noballs"])
].shape[0]

overs = f"{balls_bowled//6}.{balls_bowled%6}"

runs_conceded = bowler_data["total_runs"].sum()

if balls_bowled > 0:
    economy = round((runs_conceded * 6) / balls_bowled, 2)
else:
    economy = 0

col7, col8, col9 = st.columns(3)

col7.metric("Wickets", wickets)
col8.metric("Overs", overs)
col9.metric("Economy", economy)
st.subheader("Head To Head Analysis")
teams_all = sorted(
    pd.concat([matches["team1"], matches["team2"]])
    .dropna()
    .unique()
)

team_a = st.selectbox(
    "Select Team A",
    teams_all,
    key="team_a"
)

team_b = st.selectbox(
    "Select Team B",
    [x for x in teams_all if x != team_a],
    key="team_b"
)

h2h = matches[
    (
        ((matches["team1"] == team_a) & (matches["team2"] == team_b))
        |
        ((matches["team1"] == team_b) & (matches["team2"] == team_a))
    )
]

team_a_wins = (h2h["winner"] == team_a).sum()
team_b_wins = (h2h["winner"] == team_b).sum()

st.write("Total Matches:", len(h2h))
st.write(f"{team_a} Wins:", team_a_wins)
st.write(f"{team_b} Wins:", team_b_wins)
st.subheader("🏟 Venue Analysis")

venue_selected = st.selectbox(
    "Select Venue",
    sorted(matches["venue"].dropna().unique())
)

venue_df = matches[
    matches["venue"] == venue_selected
]

if len(venue_df) > 0:

    top_team = venue_df["winner"].value_counts().idxmax()

    st.write("Most Successful Team:", top_team)

    st.bar_chart(
        venue_df["winner"].value_counts().head(10)
    )
# Toss Decision Analysis

st.subheader("Toss Decision Analysis")

toss_data = matches["toss_decision"].value_counts()

fig, ax = plt.subplots()

ax.pie(
    toss_data.values,
    labels=toss_data.index,
    autopct="%1.1f%%"
)

st.pyplot(fig)
# Toss Winner Analysis

st.subheader("Top Toss Winning Teams")

toss_wins = matches["toss_winner"].value_counts().head(10)

fig, ax = plt.subplots()

toss_wins.plot(
    kind="bar",
    ax=ax
)

plt.xticks(rotation=45)

st.pyplot(fig)
# Match Winner Analysis

st.subheader("Most Match Winning Teams")

winner_data = matches["winner"].value_counts().head(10)

fig, ax = plt.subplots()

winner_data.plot(
    kind="bar",
    ax=ax
)

plt.xticks(rotation=45)

st.pyplot(fig)
# Toss Impact

toss_match = (
    matches["toss_winner"]
    ==
    matches["winner"]
).mean() * 100

st.subheader("Toss Impact")

st.metric(
    "Toss Winner also Won Match (%)",
    f"{round(toss_match,2)}%"
)


# ================= MATCH WINNER PREDICTION =================

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.metrics import confusion_matrix

st.subheader("🤖 IPL Match Winner Prediction")

ml_df = matches[
[
    "season",
    "city",
    "team1",
    "team2",
    "toss_winner",
    "toss_decision",
    "venue",
    "winner"
]
].dropna()

encoders = {}

for col in ml_df.columns:
    le = LabelEncoder()
    ml_df[col] = le.fit_transform(ml_df[col].astype(str))
    encoders[col] = le

X = ml_df[
[
    "season",
    "city",
    "team1",
    "team2",
    "toss_winner",
    "toss_decision",
    "venue"
]
]




y = ml_df["winner"]
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)



model = RandomForestClassifier(
    n_estimators=1000,
    max_depth=15,
    min_samples_split=5,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train, y_train)

preds = model.predict(X_test)

accuracy = accuracy_score(y_test, preds)

st.success(f"Model Accuracy: {round(accuracy*100,2)}%")
feature_df = pd.DataFrame({
    "Feature": X.columns,
    "Importance": model.feature_importances_
})

feature_df = feature_df.sort_values(
    by="Importance",
    ascending=False
)

st.subheader("Feature Importance")
st.dataframe(feature_df)

cm = confusion_matrix(y_test, preds)

st.subheader("Confusion Matrix")
st.write(cm)





# ================= USER INPUT =================

seasons = sorted(matches["season"].dropna().unique())
cities = sorted(matches["city"].dropna().unique())
teams = sorted(matches["team1"].dropna().unique())
venues = sorted(matches["venue"].dropna().unique())
decisions = sorted(matches["toss_decision"].dropna().unique())

season = st.selectbox("Season", seasons)

city = st.selectbox("City", cities)

team1 = st.selectbox("Team 1", teams)

team2 = st.selectbox(
    "Team 2",
    [team for team in teams if team != team1]
)

toss_winner = st.selectbox(
    "Toss Winner",
    [team1, team2]
)

decision = st.selectbox(
    "Toss Decision",
    decisions
)

venue = st.selectbox(
    "Venue",
    venues
)

if st.button("Predict Winner"):

    input_data = pd.DataFrame([{
        "season": encoders["season"].transform([str(season)])[0],
        "city": encoders["city"].transform([str(city)])[0],
        "team1": encoders["team1"].transform([team1])[0],
        "team2": encoders["team2"].transform([team2])[0],
        "toss_winner": encoders["toss_winner"].transform([toss_winner])[0],
        "toss_decision": encoders["toss_decision"].transform([decision])[0],
        "venue": encoders["venue"].transform([venue])[0]
    }])

    prediction = model.predict(input_data)[0]
    

    winner = encoders["winner"].inverse_transform([prediction])[0]

    st.success(f"🏆 Predicted Winner: {winner}")

