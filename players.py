import pandas as pd
import numpy as np
from nba_api.stats.endpoints import playergamelog
from nba_api.stats.static import players
from scipy.stats import norm


# ---------------------------------
# Get player ID
# ---------------------------------
def get_player_id(player_name):
    player_dict = players.find_players_by_full_name(player_name)[0]
    return player_dict["id"]


# ---------------------------------
# Get last games stats
# ---------------------------------
def get_player_points(player_name, season='2023-24'):

    player_id = get_player_id(player_name)

    gamelog = playergamelog.PlayerGameLog(
        player_id=player_id,
        season=season
    )

    df = gamelog.get_data_frames()[0]

    points = df["PTS"]

    return points


# ---------------------------------
# Probability calculator
# ---------------------------------
def probability_analysis(points, line):

    mean = np.mean(points)
    std = np.std(points)

    # probability of scoring under line
    prob_under = norm.cdf(line, mean, std)

    # probability of scoring over line
    prob_over = 1 - prob_under

    return prob_over * 100, prob_under * 100


# ---------------------------------
# Main analysis
# ---------------------------------
def analyze_player(player_name, min_line, max_line):

    points = get_player_points(player_name)

    print("\nPlayer:", player_name)
    print("Last games average:", round(points.mean(),2))
    print("Std deviation:", round(points.std(),2))
    print("-----------------------------------")

    best_pick = None
    best_prob = 0

    for line in range(min_line, max_line + 1):

        over_prob, under_prob = probability_analysis(points, line)

        print(f"\nLine: {line}")

        print(f"Over {line}: {round(over_prob,2)}%")
        print(f"Under {line}: {round(under_prob,2)}%")

        if over_prob > best_prob:
            best_prob = over_prob
            best_pick = f"Over {line}"

        if under_prob > best_prob:
            best_prob = under_prob
            best_pick = f"Under {line}"

    print("\n-----------------------------------")
    print("🔥 SAFEST PICK:")
    print(best_pick, "with", round(best_prob,2), "% probability")


# ---------------------------------
# USER INPUT
# ---------------------------------

player = input("Enter player name: ")
min_line = int(input("Minimum line from bookmaker: "))
max_line = int(input("Maximum line from bookmaker: "))

analyze_player(player, min_line, max_line)