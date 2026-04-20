import pandas as pd
import numpy as np
from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder

# -----------------------------
# GET TEAM IDS
# -----------------------------
nba_teams = teams.get_teams()

def get_team_id(name):
    for team in nba_teams:
        if team['full_name'] == name:
            return team['id']

pistons_id = get_team_id("Detroit Pistons")
magic_id = get_team_id("Orlando Magic")

# -----------------------------
# FETCH GAME DATA
# -----------------------------
pistons_games = leaguegamefinder.LeagueGameFinder(team_id_nullable=pistons_id).get_data_frames()[0]
magic_games = leaguegamefinder.LeagueGameFinder(team_id_nullable=magic_id).get_data_frames()[0]

# Convert dates
pistons_games['GAME_DATE'] = pd.to_datetime(pistons_games['GAME_DATE'])
magic_games['GAME_DATE'] = pd.to_datetime(magic_games['GAME_DATE'])

# -----------------------------
# LAST 10 GAMES FORM
# -----------------------------
pistons_last10 = pistons_games.sort_values("GAME_DATE", ascending=False).head(10)
magic_last10 = magic_games.sort_values("GAME_DATE", ascending=False).head(10)

pistons_mean = pistons_last10['PTS'].mean()
magic_mean = magic_last10['PTS'].mean()

pistons_std = pistons_last10['PTS'].std()
magic_std = magic_last10['PTS'].std()

# -----------------------------
# MONTE CARLO SIMULATION
# -----------------------------
simulations = 10000

pistons_scores = np.random.normal(pistons_mean, pistons_std, simulations)
magic_scores = np.random.normal(magic_mean, magic_std, simulations)

pistons_wins = np.sum(pistons_scores > magic_scores)
magic_wins = np.sum(magic_scores > pistons_scores)

# Win probability
pistons_prob = pistons_wins / simulations
magic_prob = magic_wins / simulations

# Total points
totals = pistons_scores + magic_scores

predicted_total = np.mean(totals)
highest_total = np.max(totals)
lowest_total = np.min(totals)

# Most likely score
avg_pistons = np.mean(pistons_scores)
avg_magic = np.mean(magic_scores)

# -----------------------------
# RESULTS
# -----------------------------
print("\n--- MONTE CARLO GAME PREDICTION ---")

print("\nProjected Score")
print("Pistons:", round(avg_pistons))
print("Magic:", round(avg_magic))

print("\nWin Probability")
print("Pistons:", round(pistons_prob*100,2), "%")
print("Magic:", round(magic_prob*100,2), "%")

print("\nProjected Total Points:", round(predicted_total))
print("Lowest Simulated Total:", round(lowest_total))
print("Highest Simulated Total:", round(highest_total))