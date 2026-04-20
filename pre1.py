import pandas as pd
from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder
from sklearn.linear_model import LinearRegression
import numpy as np

# --------------------------------------------------
# 1. GET TEAM IDs
# --------------------------------------------------

nba_teams = teams.get_teams()

def get_team_id(team_name):
    for t in nba_teams:
        if t['full_name'] == team_name:
            return t['id']

pistons_id = get_team_id("Detroit Pistons")
magic_id = get_team_id("Orlando Magic")

# --------------------------------------------------
# 2. FETCH GAME DATA
# --------------------------------------------------

pistons_games = leaguegamefinder.LeagueGameFinder(team_id_nullable=pistons_id).get_data_frames()[0]
magic_games = leaguegamefinder.LeagueGameFinder(team_id_nullable=magic_id).get_data_frames()[0]

# Convert date
pistons_games['GAME_DATE'] = pd.to_datetime(pistons_games['GAME_DATE'])
magic_games['GAME_DATE'] = pd.to_datetime(magic_games['GAME_DATE'])

# --------------------------------------------------
# 3. FIND HEAD TO HEAD MATCHUPS
# --------------------------------------------------

h2h = pistons_games[pistons_games['MATCHUP'].str.contains("ORL")]

last5_h2h = h2h.sort_values("GAME_DATE", ascending=False).head(5)

# Calculate totals
last5_h2h['TOTAL_POINTS'] = last5_h2h['PTS'] + last5_h2h['PLUS_MINUS'].abs()

lowest_total = last5_h2h['TOTAL_POINTS'].min()
highest_total = last5_h2h['TOTAL_POINTS'].max()

print("\nLast 5 H2H Games:")
print(last5_h2h[['GAME_DATE','MATCHUP','PTS','PLUS_MINUS','TOTAL_POINTS']])

print("\nLowest Total Points:", lowest_total)
print("Highest Total Points:", highest_total)

# --------------------------------------------------
# 4. TEAM AVERAGES (LAST 10)
# --------------------------------------------------

pistons_last10 = pistons_games.sort_values("GAME_DATE", ascending=False).head(10)
magic_last10 = magic_games.sort_values("GAME_DATE", ascending=False).head(10)

pistons_avg = pistons_last10['PTS'].mean()
magic_avg = magic_last10['PTS'].mean()

print("\nPistons Avg (Last10):", pistons_avg)
print("Magic Avg (Last10):", magic_avg)

# --------------------------------------------------
# 5. SIMPLE PREDICTION MODEL
# --------------------------------------------------

# dataset
data = []

for i in range(len(pistons_last10)):
    data.append([pistons_last10.iloc[i]['PTS'], magic_last10.iloc[i]['PTS']])

df = pd.DataFrame(data, columns=['Pistons','Magic'])

X = df[['Pistons']]
y = df['Magic']

model = LinearRegression()
model.fit(X,y)

pred_magic = model.predict([[pistons_avg]])[0]

print("\nPredicted Score:")
print("Pistons:", round(pistons_avg))
print("Magic:", round(pred_magic))

if pred_magic > pistons_avg:
    print("\nModel Prediction: Orlando Magic Win")
else:
    print("\nModel Prediction: Detroit Pistons Win")