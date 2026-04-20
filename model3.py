import numpy as np
import pandas as pd
from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder

SIMULATIONS = 10000
HOME_ADV = 2.5

# --------------------------------------------------
# TEAM INPUT
# --------------------------------------------------
TEAM_A = "San Antonio Spurs"
TEAM_B = "Portland Trail Blazers"

# --------------------------------------------------
# GET TEAM IDS
# --------------------------------------------------
nba_teams = teams.get_teams()

def get_id(name):
    return [t for t in nba_teams if t['full_name'] == name][0]['id']

A_ID = get_id(TEAM_A)
B_ID = get_id(TEAM_B)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
def load_games(team_id):
    df = leaguegamefinder.LeagueGameFinder(team_id_nullable=team_id).get_data_frames()[0]
    df['GAME_DATE'] = pd.to_datetime(df['GAME_DATE'])
    return df.sort_values("GAME_DATE", ascending=False)

A_games = load_games(A_ID)
B_games = load_games(B_ID)

# --------------------------------------------------
# FEATURE ENGINEERING (TEAM STRENGTH)
# --------------------------------------------------
def team_metrics(df):
    last10 = df.head(10)
    
    offense = last10['PTS'].mean()
    defense = last10['PLUS_MINUS'].mean()
    volatility = last10['PTS'].std()
    
    return offense, defense, volatility

A_off, A_def, A_std = team_metrics(A_games)
B_off, B_def, B_std = team_metrics(B_games)

# --------------------------------------------------
# SIMPLE ELO-LIKE STRENGTH MODEL
# --------------------------------------------------
A_strength = A_off + (A_def * -1)
B_strength = B_off + (B_def * -1)

A_expected = (A_strength - B_strength) / 2 + HOME_ADV
B_expected = (B_strength - A_strength) / 2

# --------------------------------------------------
# MONTE CARLO SIMULATION (10,000 GAMES)
# --------------------------------------------------
A_scores = np.random.normal(A_expected, A_std, SIMULATIONS)
B_scores = np.random.normal(B_expected, B_std, SIMULATIONS)

A_wins = np.sum(A_scores > B_scores)
B_wins = np.sum(B_scores > A_scores)

A_prob = A_wins / SIMULATIONS
B_prob = B_wins / SIMULATIONS

totals = A_scores + B_scores

# --------------------------------------------------
# IMPLIED ODDS (BETTING VALUE)
# --------------------------------------------------
A_fair_odds = 1 / A_prob
B_fair_odds = 1 / B_prob

# Example sportsbook line (you can change)
sportsbook_A_odds = 1.90
sportsbook_B_odds = 1.90

# Expected Value (EV)
A_ev = (A_prob * sportsbook_A_odds) - 1
B_ev = (B_prob * sportsbook_B_odds) - 1

# --------------------------------------------------
# RESULTS ENGINE
# --------------------------------------------------
print("\n===================================")
print("NBA BETTING AI SYSTEM (PRO VERSION)")
print("===================================")

print(f"\nMatchup: {TEAM_A} vs {TEAM_B}")

print("\n--- PREDICTED SCORE ---")
print(TEAM_A, ":", round(np.mean(A_scores)))
print(TEAM_B, ":", round(np.mean(B_scores)))

print("\n--- WIN PROBABILITY ---")
print(TEAM_A, ":", round(A_prob * 100, 2), "%")
print(TEAM_B, ":", round(B_prob * 100, 2), "%")

print("\n--- TOTAL POINTS ---")
print("Projected Total:", round(np.mean(totals)))
print("5% Low:", round(np.percentile(totals, 5)))
print("95% High:", round(np.percentile(totals, 95)))

print("\n--- FAIR ODDS ---")
print(TEAM_A, ":", round(A_fair_odds, 2))
print(TEAM_B, ":", round(B_fair_odds, 2))

print("\n--- EXPECTED VALUE (EV) ---")
print(TEAM_A, ":", round(A_ev, 3))
print(TEAM_B, ":", round(B_ev, 3))

print("\n--- BETTING SIGNAL ---")

if A_ev > 0:
    print("VALUE BET: ", TEAM_A)
elif B_ev > 0:
    print("VALUE BET: ", TEAM_B)
else:
    print("NO VALUE EDGE FOUND")