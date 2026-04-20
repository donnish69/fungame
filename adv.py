from nba_api.stats.endpoints import boxscoreadvancedv2
import pandas as pd

# The unique ID for Lakers vs Rockets Game 1 (Apr 18, 2026)
game_id = '0042500151' 

# 1. Fetch Advanced Box Score
# This includes 'Pace', 'Offensive Rating', and 'Defensive Rating'
box = boxscoreadvancedv2.BoxScoreAdvancedV2(game_id=game_id)
team_stats = box.get_data_frames()[1] # [1] contains team-level stats

# 2. Extract key metrics for your model
# We want to see how efficient they were per 100 possessions
stats_summary = team_stats[['TEAM_NAME', 'OFF_RATING', 'DEF_RATING', 'PACE', 'TS_PCT']]

print("--- Game 1 Advanced Metrics ---")
print(stats_summary)

# 3. Calculate the 'True' performance
# If a team has an OFF_RATING higher than their season average, they overperformed.