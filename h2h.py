from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder
import pandas as pd

# 1. Get IDs for both teams
nba_teams = teams.get_teams()
lakers_id = [t for t in nba_teams if t['full_name'] == 'Los Angeles Lakers'][0]['id']
rockets_id = [t for t in nba_teams if t['full_name'] == 'Houston Rockets'][0]['id']

# 2. Query for Lakers games WHERE the opponent was the Rockets
# vs_team_id_nullable is the key here
gamefinder = leaguegamefinder.LeagueGameFinder(
    team_id_nullable=lakers_id, 
    vs_team_id_nullable=rockets_id
)
h2h_games = gamefinder.get_data_frames()[0]

# 3. Filter for recent seasons (e.g., since 2023)
h2h_recent = h2h_games[h2h_games['SEASON_ID'].str[-4:] >= '2023']

# 4. Calculate Stats for your model
avg_lakers_pts = h2h_recent['PTS'].mean()
# To get Rockets pts, we look at what the Lakers ALLOWED
avg_rockets_pts = (h2h_recent['PTS'] - h2h_recent['PLUS_MINUS']).mean()
win_rate = (h2h_recent['WL'] == 'W').mean()

print(f"H2H Stats since 2023 ({len(h2h_recent)} games):")
print(f"Lakers Win Rate: {win_rate:.1%}")
print(f"Avg Lakers Score: {avg_lakers_pts:.1f}")
print(f"Avg Rockets Score: {avg_rockets_pts:.1f}")
print(f"Average Margin: {h2h_recent['PLUS_MINUS'].mean():.1f}")