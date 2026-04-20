import numpy as np
import pandas as pd
from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder

# -----------------------------
# CONFIG
# -----------------------------
TEAM_A = "San Antonio Spurs"
TEAM_B = "Portland Trail Blazers"
SIMULATIONS = 10000

# Home advantage (NBA average ~2.5 pts)
HOME_ADV = 2.5

# -----------------------------
# GET TEAM IDS
# -----------------------------
nba_teams = teams.get_teams()

def get_id(name):
    return [t for t in nba_teams if t['full_name'] == name][0]['id']

team_a_id = get_id(TEAM_A)
team_b_id = get_id(TEAM_B)

# -----------------------------
# FETCH DATA
# -----------------------------
a_games = leaguegamefinder.LeagueGameFinder(team_id_nullable=team_a_id).get_data_frames()[0]
b_games = leaguegamefinder.LeagueGameFinder(team_id_nullable=team_b_id).get_data_frames()[0]

a_games['GAME_DATE'] = pd.to_datetime(a_games['GAME_DATE'])
b_games['GAME_DATE'] = pd.to_datetime(b_games['GAME_DATE'])

# -----------------------------
# SPLIT HOME / AWAY PERFORMANCE
# -----------------------------
def split_stats(df):
    home = df[df['MATCHUP'].str.contains("vs")]['PTS']
    away = df[df['MATCHUP'].str.contains("@")]['PTS']
    return home.mean(), away.mean()

a_home, a_away = split_stats(a_games)
b_home, b_away = split_stats(b_games)

# -----------------------------
# OFFENSIVE / DEFENSIVE RATINGS (simplified proxy)
# -----------------------------
a_off = a_games['PTS'].mean()
a_def = a_games['PLUS_MINUS'].mean()

b_off = b_games['PTS'].mean()
b_def = b_games['PLUS_MINUS'].mean()

# -----------------------------
# BASE EXPECTED POINTS MODEL
# -----------------------------
a_expected = (a_off + b_def * -1) / 2
b_expected = (b_off + a_def * -1) / 2

# Apply home advantage (Team A assumed home)
a_expected += HOME_ADV

# -----------------------------
# STANDARD DEVIATION (game volatility)
# -----------------------------
a_std = a_games['PTS'].std()
b_std = b_games['PTS'].std()

# -----------------------------
# MONTE CARLO SIMULATION
# -----------------------------
a_scores = np.random.normal(a_expected, a_std, SIMULATIONS)
b_scores = np.random.normal(b_expected, b_std, SIMULATIONS)

a_wins = np.sum(a_scores > b_scores)
b_wins = np.sum(b_scores > a_scores)

a_win_prob = a_wins / SIMULATIONS
b_win_prob = b_wins / SIMULATIONS

totals = a_scores + b_scores

# -----------------------------
# IMPLIED EDGE (BETTING VALUE)
# -----------------------------
fair_a_odds = 1 / a_win_prob
fair_b_odds = 1 / b_win_prob

# -----------------------------
# OUTPUT
# -----------------------------
print("\n==============================")
print("PRO NBA MONTE CARLO MODEL")
print("==============================")

print(f"\nMatchup: {TEAM_A} vs {TEAM_B}")

print("\n--- PROJECTED SCORE ---")
print(TEAM_A, ":", round(np.mean(a_scores)))
print(TEAM_B, ":", round(np.mean(b_scores)))

print("\n--- WIN PROBABILITY ---")
print(TEAM_A, ":", round(a_win_prob * 100, 2), "%")
print(TEAM_B, ":", round(b_win_prob * 100, 2), "%")

print("\n--- TOTALS (BETTING RANGE) ---")
print("Projected Total:", round(np.mean(totals)))
print("Low Range:", round(np.percentile(totals, 5)))
print("High Range:", round(np.percentile(totals, 95)))

print("\n--- BETTING INSIGHT ---")
if np.mean(totals) > 228:
    print("Lean: OVER (fast/high scoring matchup)")
else:
    print("Lean: UNDER (slower defensive matchup)")

print("\n--- FAIR ODDS (THEORETICAL) ---")
print(TEAM_A, ":", round(fair_a_odds, 2))
print(TEAM_B, ":", round(fair_b_odds, 2))