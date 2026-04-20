import pandas as pd
import numpy as np
from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder

# -----------------------------
# Get Team IDs
# -----------------------------
team_list = teams.get_teams()

pistons_id = [t for t in team_list if t['full_name'] == 'Detroit Pistons'][0]['id']
magic_id = [t for t in team_list if t['full_name'] == 'Orlando Magic'][0]['id']


# -----------------------------
# Get Game Logs
# -----------------------------
gamefinder_pistons = leaguegamefinder.LeagueGameFinder(team_id_nullable=pistons_id)
gamefinder_magic = leaguegamefinder.LeagueGameFinder(team_id_nullable=magic_id)

pistons_games = gamefinder_pistons.get_data_frames()[0]
magic_games = gamefinder_magic.get_data_frames()[0]


# -----------------------------
# Last 10 Games Form
# -----------------------------
pistons_recent = pistons_games.sort_values('GAME_DATE', ascending=False).head(10)
magic_recent = magic_games.sort_values('GAME_DATE', ascending=False).head(10)

pistons_avg_pts = pistons_recent['PTS'].mean()
magic_avg_pts = magic_recent['PTS'].mean()


# -----------------------------
# Head-to-Head Games
# -----------------------------
h2h = pistons_games[pistons_games['MATCHUP'].str.contains('ORL')]

last5_h2h = h2h.sort_values('GAME_DATE', ascending=False).head(5)

# Estimate opponent score
last5_h2h['OPP_PTS'] = last5_h2h['PTS'] - last5_h2h['PLUS_MINUS']

last5_h2h['TOTAL_POINTS'] = last5_h2h['PTS'] + last5_h2h['OPP_PTS']

highest_total = last5_h2h['TOTAL_POINTS'].max()
lowest_total = last5_h2h['TOTAL_POINTS'].min()
avg_total = last5_h2h['TOTAL_POINTS'].mean()


# -----------------------------
# Simple Betting Projection
# -----------------------------
projected_pistons = (pistons_avg_pts + last5_h2h['PTS'].mean()) / 2
projected_magic = (magic_avg_pts + last5_h2h['OPP_PTS'].mean()) / 2

projected_total = projected_pistons + projected_magic


# -----------------------------
# Win Probability Simulation
# -----------------------------
simulations = 10000

pistons_scores = np.random.normal(projected_pistons, 10, simulations)
magic_scores = np.random.normal(projected_magic, 10, simulations)

pistons_wins = np.sum(pistons_scores > magic_scores)
magic_wins = np.sum(magic_scores > pistons_scores)

pistons_prob = pistons_wins / simulations
magic_prob = magic_wins / simulations


# -----------------------------
# Results
# -----------------------------
print("\nLAST 5 HEAD-TO-HEAD")
print(last5_h2h[['GAME_DATE','MATCHUP','PTS','OPP_PTS','TOTAL_POINTS']])

print("\nHighest Total:", highest_total)
print("Lowest Total:", lowest_total)
print("Average Total:", round(avg_total,2))

print("\nProjected Score")
print("Detroit Pistons:", round(projected_pistons))
print("Orlando Magic:", round(projected_magic))

print("\nProjected Game Total:", round(projected_total))

print("\nWin Probability")
print("Pistons:", round(pistons_prob*100,2), "%")
print("Magic:", round(magic_prob*100,2), "%")