from nba_api.stats.static import players

nba_players = players.get_players()
print(nba_players[:5])