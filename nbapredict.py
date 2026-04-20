import pandas as pd
from nba_api.stats.endpoints import leaguegamefinder
from nba_api.stats.static import teams


def get_team_id(team_name):
    nba_teams = teams.get_teams()
    for t in nba_teams:
        if t["full_name"].lower() == team_name.lower():
            return t["id"]
    return None


def analyze_h2h(team1_name, team2_name):

    team1_id = get_team_id(team1_name)
    team2_id = get_team_id(team2_name)

    if team1_id is None or team2_id is None:
        print("Invalid team name.")
        return

    # get all games for team1
    finder = leaguegamefinder.LeagueGameFinder(team_id_nullable=team1_id)
    games = finder.get_data_frames()[0]

    # filter by opponent team ID
    h2h = games[games["MATCHUP"].str.contains(teams.find_team_name_by_id(team2_id)['abbreviation'])]

    # last 6
    h2h = h2h.sort_values("GAME_DATE", ascending=False).head(6)

    if h2h.empty:
        print("No H2H games found.")
        return

    team1_scores = []
    team2_scores = []
    totals = []

    print(f"\nLast 6 H2H: {team1_name} vs {team2_name}\n")

    for _, row in h2h.iterrows():

        game_id = row["GAME_ID"]

        game = leaguegamefinder.LeagueGameFinder(game_id_nullable=game_id)
        df = game.get_data_frames()[0]

        t1 = df[df["TEAM_ID"] == team1_id]["PTS"].values[0]
        t2 = df[df["TEAM_ID"] == team2_id]["PTS"].values[0]

        team1_scores.append(t1)
        team2_scores.append(t2)
        totals.append(t1 + t2)

        print(f"{team1_name} {t1} - {t2} {team2_name}")

    print("\n------ Statistics ------")

    avg_total = sum(totals) / len(totals)

    print("Average Total Points:", round(avg_total, 2))

    print(f"\n{team1_name} Min:", min(team1_scores))
    print(f"{team1_name} Max:", max(team1_scores))

    print(f"\n{team2_name} Min:", min(team2_scores))
    print(f"{team2_name} Max:", max(team2_scores))

    print("\nMinimum Combined Score:", min(totals))
    print("Maximum Combined Score:", max(totals))


if __name__ == "__main__":

    team1 = input("Enter Team 1: ")
    team2 = input("Enter Team 2: ")

    analyze_h2h(team1, team2)