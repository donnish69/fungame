import pandas as pd
import numpy as np
from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder
import sys

# --------------------------------------------------
# INPUT TEAMS (you can change these anytime)
# --------------------------------------------------
team1_name = "San Antonio Spurs"
team2_name = "Portland Trail Blazers"

SIMULATIONS = 10000

# --------------------------------------------------
# GET TEAM IDS
# --------------------------------------------------
nba_teams = teams.get_teams()

def get_team_id(name):
    for t in nba_teams:
        if t['full_name'] == name:
            return t['id']

team1_id = get_team_id(team1_name)
team2_id = get_team_id(team2_name)

# --------------------------------------------------
# FETCH GAME DATA
# --------------------------------------------------
team1_games = leaguegamefinder.LeagueGameFinder(team_id_nullable=team1_id).get_data_frames()[0]
team2_games = leaguegamefinder.LeagueGameFinder(team_id_nullable=team2_id).get_data_frames()[0]

# Convert dates
team1_games['GAME_DATE'] = pd.to_datetime(team1_games['GAME_DATE'])
team2_games['GAME_DATE'] = pd.to_datetime(team2_games['GAME_DATE'])

# --------------------------------------------------
# RECENT FORM (LAST 10 GAMES)
# --------------------------------------------------
t1_recent = team1_games.sort_values("GAME_DATE", ascending=False).head(10)
t2_recent = team2_games.sort_values("GAME_DATE", ascending=False).head(10)

t1_mean = t1_recent['PTS'].mean()
t2_mean = t2_recent['PTS'].mean()

t1_std = t1_recent['PTS'].std()
t2_std = t2_recent['PTS'].std()

# --------------------------------------------------
# MONTE CARLO SIMULATION
# --------------------------------------------------
t1_scores = np.random.normal(t1_mean, t1_std, SIMULATIONS)
t2_scores = np.random.normal(t2_mean, t2_std, SIMULATIONS)

t1_wins = np.sum(t1_scores > t2_scores)
t2_wins = np.sum(t2_scores > t1_scores)

t1_prob = t1_wins / SIMULATIONS
t2_prob = t2_wins / SIMULATIONS

# Totals
totals = t1_scores + t2_scores

# --------------------------------------------------
# RESULTS
# --------------------------------------------------
print("\n===================================")
print("MONTE CARLO NBA PREDICTOR")
print("===================================")

print(f"\nMatchup: {team1_name} vs {team2_name}")

print("\n--- PROJECTED SCORE ---")
print(team1_name, ":", round(np.mean(t1_scores)))
print(team2_name, ":", round(np.mean(t2_scores)))

print("\n--- WIN PROBABILITY ---")
print(team1_name, ":", round(t1_prob * 100, 2), "%")
print(team2_name, ":", round(t2_prob * 100, 2), "%")

print("\n--- TOTAL POINTS ---")
print("Projected Total:", round(np.mean(totals)))
print("Lowest Simulated:", round(np.min(totals)))
print("Highest Simulated:", round(np.max(totals)))

print("\n--- BETTING READ ---")
if np.mean(totals) > 225:
    print("Lean: OVER (High scoring simulation)")
else:
    print("Lean: UNDER (Low scoring simulation)")