import numpy as np
import pandas as pd
from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder

SIMULATIONS = 15000
HOME_ADV = 2.8
K_FACTOR = 20  # ELO sensitivity

TEAM_A = "San Antonio Spurs"
TEAM_B = "Portland Trail Blazers"

# --------------------------------------------------
# TEAM IDS
# --------------------------------------------------
nba_teams = teams.get_teams()

def get_id(name):
    return [t for t in nba_teams if t['full_name'] == name][0]['id']

A_ID = get_id(TEAM_A)
B_ID = get_id(TEAM_B)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
def load(team_id):
    df = leaguegamefinder.LeagueGameFinder(team_id_nullable=team_id).get_data_frames()[0]
    df['GAME_DATE'] = pd.to_datetime(df['GAME_DATE'])
    return df.sort_values("GAME_DATE", ascending=False)

A = load(A_ID)
B = load(B_ID)

# --------------------------------------------------
# RECENCY WEIGHTING (last 15 games)
# --------------------------------------------------
def weighted_avg(df):
    df = df.head(15).copy()
    weights = np.linspace(1, 2, len(df))  # more weight to recent games
    pts = df['PTS'].values
    return np.sum(pts * weights) / np.sum(weights)

A_off = weighted_avg(A)
B_off = weighted_avg(B)

# defensive proxy (plus-minus)
A_def = A['PLUS_MINUS'].head(15).mean()
B_def = B['PLUS_MINUS'].head(15).mean()

# volatility
A_std = A['PTS'].head(15).std()
B_std = B['PTS'].head(15).std()

# --------------------------------------------------
# ELO SYSTEM
# --------------------------------------------------
def compute_elo(df, base=1500):
    elo = base
    for i in range(len(df)):
        margin = df.iloc[i]['PLUS_MINUS']
        elo += K_FACTOR * np.tanh(margin / 10)
    return elo

A_elo = compute_elo(A)
B_elo = compute_elo(B)

elo_diff = (A_elo - B_elo) / 25

# --------------------------------------------------
# EXPECTED POINTS MODEL (HYBRID)
# --------------------------------------------------
A_expected = A_off + (B_def * -1) + elo_diff + HOME_ADV
B_expected = B_off + (A_def * -1) - elo_diff

# clamp unrealistic values
A_expected = max(95, min(125, A_expected))
B_expected = max(95, min(125, B_expected))

# --------------------------------------------------
# MONTE CARLO SIMULATION
# --------------------------------------------------
A_scores = np.random.normal(A_expected, A_std, SIMULATIONS)
B_scores = np.random.normal(B_expected, B_std, SIMULATIONS)

A_wins = np.sum(A_scores > B_scores)
B_wins = np.sum(B_scores > A_scores)

A_prob = A_wins / SIMULATIONS
B_prob = B_wins / SIMULATIONS

totals = A_scores + B_scores

# --------------------------------------------------
# FAIR ODDS + EV MODEL
# --------------------------------------------------
A_fair = 1 / A_prob
B_fair = 1 / B_prob

# assumed sportsbook odds
book_odds = 1.90

A_ev = (A_prob * book_odds) - 1
B_ev = (B_prob * book_odds) - 1

# --------------------------------------------------
# LOGGING SYSTEM (self-improving model base)
# --------------------------------------------------
log = pd.DataFrame([{
    "team_a": TEAM_A,
    "team_b": TEAM_B,
    "a_expected": A_expected,
    "b_expected": B_expected,
    "a_prob": A_prob,
    "b_prob": B_prob,
    "total_mean": np.mean(totals)
}])

log.to_csv("nba_model_log.csv", mode='a', header=False, index=False)

# --------------------------------------------------
# OUTPUT
# --------------------------------------------------
print("\n===================================")
print("ELITE NBA BETTING AI SYSTEM")
print("===================================")

print(f"\nMatchup: {TEAM_A} vs {TEAM_B}")

print("\n--- ELO RATING ---")
print(TEAM_A, ":", round(A_elo))
print(TEAM_B, ":", round(B_elo))

print("\n--- PROJECTED SCORE ---")
print(TEAM_A, ":", round(np.mean(A_scores)))
print(TEAM_B, ":", round(np.mean(B_scores)))

print("\n--- WIN PROBABILITY ---")
print(TEAM_A, ":", round(A_prob * 100, 2), "%")
print(TEAM_B, ":", round(B_prob * 100, 2), "%")

print("\n--- TOTALS ---")
print("Projected:", round(np.mean(totals)))
print("Range:", round(np.percentile(totals, 5)), "-", round(np.percentile(totals, 95)))

print("\n--- FAIR ODDS ---")
print(TEAM_A, ":", round(A_fair, 2))
print(TEAM_B, ":", round(B_fair, 2))

print("\n--- EXPECTED VALUE ---")
print(TEAM_A, ":", round(A_ev, 3))
print(TEAM_B, ":", round(B_ev, 3))

print("\n--- BETTING EDGE ---")
if A_ev > 0:
    print("VALUE BET: ", TEAM_A)
elif B_ev > 0:
    print("VALUE BET: ", TEAM_B)
else:
    print("NO EDGE DETECTED")