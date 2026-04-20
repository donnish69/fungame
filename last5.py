import pandas as pd
from nba_api.stats.endpoints import leaguegamefinder
from nba_api.stats.static import teams

TEAM_A = "San Antonio Spurs"
TEAM_B = "Portland Trail Blazers"


def get_team_id(name):
    nba_teams = teams.get_teams()
    for t in nba_teams:
        if t["full_name"] == name:
            return t["id"]


def get_games(team_id):
    gf = leaguegamefinder.LeagueGameFinder(team_id_nullable=team_id)
    games = gf.get_data_frames()[0]
    games["GAME_DATE"] = pd.to_datetime(games["GAME_DATE"])
    return games.sort_values("GAME_DATE", ascending=False)


def get_h2h(teamA_games, opponent_abbrev, n=5):
    h2h = teamA_games[teamA_games["MATCHUP"].str.contains(opponent_abbrev)]
    return h2h.head(n)


def get_other_games(team_games, opponent_abbrev, n=5):
    others = team_games[~team_games["MATCHUP"].str.contains(opponent_abbrev)]
    return others.head(n)


def main():

    sas_id = get_team_id(TEAM_A)
    por_id = get_team_id(TEAM_B)

    sas_games = get_games(sas_id)
    por_games = get_games(por_id)

    # --- H2H ---
    h2h = get_h2h(sas_games, "POR", 5)

    print("\n===== LAST 5 H2H: SAS vs POR =====\n")

    total_points = []

    for i, row in h2h.iterrows():

        if "vs." in row["MATCHUP"]:
            sas_pts = row["PTS"]
            por_pts = row["PLUS_MINUS"] * -1 + sas_pts
        else:
            sas_pts = row["PTS"]
            por_pts = row["PLUS_MINUS"] * -1 + sas_pts

        total_points.append(sas_pts + por_pts)

        print(row["GAME_DATE"].date(),
              "| SAS:", sas_pts,
              "| POR:", por_pts)

    avg_total = sum(total_points) / len(total_points)

    print("\nAverage total points in last 5 H2H:", round(avg_total, 2))

    # --- SAS vs other teams ---
    sas_other = get_other_games(sas_games, "POR", 5)

    sas_points = sas_other["PTS"].tolist()

    print("\n===== SAS LAST 5 vs OTHER TEAMS =====\n")

    for i, row in sas_other.iterrows():
        print(row["GAME_DATE"].date(),
              "|", row["MATCHUP"],
              "| SAS:", row["PTS"])

    print("\nSAS Min Points:", min(sas_points))
    print("SAS Max Points:", max(sas_points))

    # --- POR vs other teams ---
    por_other = get_other_games(por_games, "SAS", 5)

    por_points = por_other["PTS"].tolist()

    print("\n===== POR LAST 5 vs OTHER TEAMS =====\n")

    for i, row in por_other.iterrows():
        print(row["GAME_DATE"].date(),
              "|", row["MATCHUP"],
              "| POR:", row["PTS"])

    print("\nPOR Min Points:", min(por_points))
    print("POR Max Points:", max(por_points))


if __name__ == "__main__":
    main()