"""
build_data.py

This script rebuilds the two dataset files used as ground truth for this project.
All numbers are transcribed from the official Syracuse Athletics 2024 Women's
Lacrosse cumulative statistics page:

    https://cuse.com/sports/womens-lacrosse/stats/2024

Nothing here is invented. The script exists so that anyone can see exactly where
the data came from and regenerate the CSVs without me shipping the files in git.

Run it with:  python build_data.py
It writes two files into the data/ folder:
    data/wlax_2024_games.csv     one row per game (22 games)
    data/wlax_2024_players.csv   one row per player (34 players)

After writing, it prints a few season totals so you can confirm the data loaded
correctly against the known official totals (335 goals, 150 assists, 16-6 record).
"""

import csv
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# ---------------------------------------------------------------------------
# GAME LOG
# One row per game, in season order.
# goals_for and goals_against are the final score.
# home_away and event come from the official schedule page.
# opp_rank is the opponent's national ranking shown at game time, or blank if
# the opponent was unranked. Blank cells are intentional missing values.
# The remaining columns are Syracuse's team box score for that game.
# ---------------------------------------------------------------------------
game_columns = [
    "game_no", "date", "opponent", "opp_rank", "home_away", "event",
    "result", "overtime", "goals_for", "goals_against",
    "goals", "assists", "points", "shots", "shot_pct", "sog", "sog_pct",
    "ground_balls", "turnovers", "caused_turnovers", "draw_controls",
]

games = [
    [1,  "2024-02-10", "Northwestern",   1,  "Away",    "Regular",         "L", "N", 15, 18, 15,  7, 22, 28, 0.536, 22, 0.786, 12, 14, 12, 13],
    [2,  "2024-02-14", "Army",          18,  "Home",    "Regular",         "W", "N", 18,  7, 18, 13, 31, 31, 0.581, 23, 0.742, 12, 15,  8, 16],
    [3,  "2024-02-17", "Maryland",       9,  "Home",    "Regular",         "L", "Y",  8,  9,  8,  3, 11, 24, 0.333, 17, 0.708, 17, 12,  8, 12],
    [4,  "2024-02-24", "Notre Dame",     2,  "Away",    "Regular",         "W", "N", 16, 14, 16,  7, 23, 25, 0.640, 20, 0.800, 14, 13, 12, 18],
    [5,  "2024-03-02", "Duke",          "",  "Home",    "Regular",         "W", "N", 15,  8, 15,  6, 21, 35, 0.429, 26, 0.743, 21, 17, 16, 20],
    [6,  "2024-03-05", "Stony Brook",   12,  "Home",    "Regular",         "L", "Y", 12, 13, 12,  7, 19, 27, 0.444, 16, 0.593, 13, 14, 10, 14],
    [7,  "2024-03-09", "Virginia Tech", "",  "Away",    "Regular",         "W", "N", 15,  5, 15,  4, 19, 32, 0.469, 26, 0.813, 16, 19, 11, 13],
    [8,  "2024-03-16", "North Carolina", 9,  "Home",    "Regular",         "W", "N", 20,  5, 20, 12, 32, 38, 0.526, 27, 0.711, 18, 11, 12, 18],
    [9,  "2024-03-19", "UAlbany",       "",  "Home",    "Regular",         "W", "N", 20, 11, 20,  9, 29, 42, 0.476, 32, 0.762, 21, 15, 10, 16],
    [10, "2024-03-23", "Virginia",       9,  "Away",    "Regular",         "W", "N", 15, 14, 15, 10, 25, 30, 0.500, 22, 0.733, 13, 16, 11, 21],
    [11, "2024-03-27", "Loyola",         7,  "Home",    "Regular",         "W", "N", 16, 13, 16,  3, 19, 38, 0.421, 26, 0.684, 17, 10, 12, 12],
    [12, "2024-03-30", "Louisville",    "",  "Home",    "Regular",         "W", "N", 22, 12, 22, 10, 32, 38, 0.579, 27, 0.711, 14, 16,  7, 24],
    [13, "2024-04-02", "Cornell",       "",  "Away",    "Regular",         "W", "N", 17,  4, 17,  3, 20, 38, 0.447, 26, 0.684, 11, 19,  6, 20],
    [14, "2024-04-06", "Pittsburgh",    "",  "Home",    "Regular",         "W", "N", 16,  7, 16,  7, 23, 34, 0.471, 23, 0.676, 12, 14, 10, 19],
    [15, "2024-04-13", "Clemson",       "",  "Away",    "Regular",         "W", "N", 15,  6, 15,  6, 21, 38, 0.395, 29, 0.763, 21, 14, 10, 17],
    [16, "2024-04-18", "Boston College", 6,  "Away",    "Regular",         "L", "Y", 10, 11, 10,  4, 14, 26, 0.385, 16, 0.615,  7, 15,  8, 14],
    [17, "2024-04-23", "Louisville",    "",  "Neutral", "ACC Tournament",  "W", "N", 17,  8, 17,  6, 23, 37, 0.459, 26, 0.703, 22, 13, 12, 18],
    [18, "2024-04-26", "Virginia",      "",  "Neutral", "ACC Tournament",  "W", "N", 19,  4, 19,  4, 23, 33, 0.576, 29, 0.879, 12, 11, 10, 22],
    [19, "2024-04-28", "Boston College","",  "Neutral", "ACC Tournament",  "L", "N",  8, 15,  8,  2, 10, 31, 0.258, 18, 0.581,  8, 13,  4, 18],
    [20, "2024-05-12", "Stony Brook",   "",  "Home",    "NCAA Tournament", "W", "N", 15, 10, 15, 11, 26, 28, 0.536, 23, 0.821, 19, 16,  6, 22],
    [21, "2024-05-16", "Yale",          "",  "Home",    "NCAA Tournament", "W", "N", 19,  9, 19, 12, 31, 35, 0.543, 28, 0.800, 15, 12,  6, 22],
    [22, "2024-05-24", "Boston College","",  "Neutral", "NCAA Tournament", "L", "N",  7, 10,  7,  4, 11, 28, 0.250, 19, 0.679, 12, 17,  9, 15],
]

# ---------------------------------------------------------------------------
# PLAYER SEASON TOTALS
# One row per player, full roster. Names written as First Last for readability.
# ---------------------------------------------------------------------------
player_columns = [
    "number", "player", "gp", "gs", "goals", "assists", "points",
    "shots", "shot_pct", "sog", "sog_pct", "gwg", "fpg", "fps",
    "ground_balls", "turnovers", "caused_turnovers", "draw_controls",
    "fouls", "red_cards", "yellow_cards", "green_cards",
]

players = [
    [24, "Emma Tyrrell",       22, 22, 70, 22, 92, 135, 0.519, 102, 0.756, 4, 12, 26, 21, 29,  7,   6,  7, 0, 0, 3],
    [1,  "Olivia Adamson",     22, 22, 58, 25, 83, 109, 0.532,  77, 0.706, 1, 14, 22, 12, 29,  7,   6,  9, 0, 0, 5],
    [44, "Emma Ward",          22, 22, 44, 37, 81,  90, 0.489,  69, 0.767, 2,  5, 12, 10, 32,  3,   0,  5, 0, 0, 2],
    [15, "Natalie Smith",      21, 21, 44, 10, 54,  91, 0.484,  68, 0.747, 3, 14, 27, 11, 24,  8,  36, 26, 0, 6, 4],
    [6,  "Payton Rowley",      19,  0, 23, 15, 38,  55, 0.418,  42, 0.764, 2,  5,  9,  5, 15,  1,   0,  0, 0, 0, 2],
    [49, "Maddy Baxter",       22, 22, 30,  6, 36,  64, 0.469,  44, 0.688, 0,  6, 12, 14, 20, 12,  14, 26, 0, 5, 7],
    [35, "Savannah Sweitzer",  21,  0, 24,  9, 33,  54, 0.444,  39, 0.722, 0,  2,  7,  8, 16,  0,   0,  6, 0, 2, 2],
    [5,  "Emma Muchnick",      22,  0, 14, 13, 27,  42, 0.333,  30, 0.714, 0,  4, 11, 15, 27,  5,  20, 16, 0, 3, 0],
    [33, "Joely Caramelli",    22,  0, 11,  3, 14,  28, 0.393,  20, 0.714, 3,  2,  4, 10, 14, 10,   1, 12, 0, 4, 0],
    [19, "Gracie Britton",     17,  0,  7,  4, 11,  17, 0.412,  11, 0.647, 0,  1,  3,  1,  9,  0,   0,  0, 0, 0, 0],
    [28, "Meghan Rode",         9,  0,  8,  1,  9,  11, 0.727,   8, 0.727, 1,  0,  0,  3,  7,  0,   0,  0, 0, 0, 0],
    [3,  "Ryann Banks",         4,  0,  0,  1,  1,   1, 0.000,   0, 0.000, 0,  0,  0,  0,  1,  0,   0,  0, 0, 0, 0],
    [12, "Katie Goodale",      21, 21,  0,  1,  1,   4, 0.000,   1, 0.250, 0,  0,  1, 43,  9, 45,  47, 45, 0, 2, 5],
    [16, "Coco Vandiver",      22, 22,  0,  1,  1,   1, 0.000,   0, 0.000, 0,  0,  0, 19,  6, 18,   2, 21, 0, 4, 5],
    [20, "Mackenzie Rich",     10,  0,  0,  1,  1,   2, 0.000,   1, 0.500, 0,  0,  0,  4,  5,  2,   0,  1, 0, 0, 0],
    [31, "Hallie Simkins",     22, 22,  0,  1,  1,   0, 0.000,   0, 0.000, 0,  0,  0, 26,  9, 18,   0, 41, 0, 1, 0],
    [4,  "Kaci Benoit",        22, 22,  1,  0,  1,   3, 0.333,   2, 0.667, 0,  0,  0, 21,  4, 15,   4, 17, 0, 4, 0],
    [30, "Superia Clark",       9,  0,  1,  0,  1,   1, 1.000,   1, 1.000, 0,  0,  0,  1,  2,  0,   2,  2, 0, 0, 0],
    [0,  "Daniella Guyette",    7,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  1,  3,  0,   0,  0, 0, 0, 0],
    [2,  "Delaney Sweitzer",   22, 22,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0, 54,  9, 25,   0,  1, 0, 0, 0],
    [7,  "Ana Horvit",          7,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  1,  1,  0,   0,  1, 0, 0, 0],
    [8,  "Kate Mashewske",     22, 22,  0,  0,  0,   2, 0.000,   2, 1.000, 0,  0,  0,  1, 23,  1, 234, 26, 0, 0, 0],
    [9,  "Julia Basciano",      9,  1,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  0,  1,  0,   0,  5, 0, 0, 1],
    [10, "Faith Wooters",       5,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  0,  0,  0,   0,  0, 0, 0, 0],
    [17, "McKenzie Olsen",     21,  1,  0,  0,  0,   4, 0.000,   2, 0.500, 0,  0,  1,  2,  1,  2,   0,  4, 0, 0, 2],
    [18, "Carlie Desimone",     9,  0,  0,  0,  0,   1, 0.000,   1, 1.000, 0,  0,  0,  0,  2,  0,   0,  0, 0, 0, 0],
    [25, "Ella Blesi",          8,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  1,  1,  0,   1,  1, 0, 0, 0],
    [27, "Izzy Lahah",          7,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  1,  1,  0,   0,  1, 0, 0, 0],
    [32, "Gwenna Gentle",       1,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  0,  0,  0,   0,  0, 0, 0, 0],
    [34, "Chloe Bethea-Jones",  7,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  1,  0,  1,   0,  0, 0, 0, 0],
    [36, "Evan Johnston",       6,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  0,  0,  3,   0,  0, 0, 0, 0],
    [45, "Bianca Chevarie",    22, 22,  0,  0,  0,   1, 0.000,   1, 1.000, 0,  0,  0, 40,  5, 27,   3, 35, 0, 4, 0],
    [50, "Tate Paulson",        1,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  1,  0,  0,   0,  0, 0, 0, 0],
    [77, "Lauren Call",         5,  0,  0,  0,  0,   0, 0.000,   0, 0.000, 0,  0,  0,  0,  1,  0,   5,  1, 0, 0, 0],
]


def write_csv(path, columns, rows):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    games_path = os.path.join(DATA_DIR, "wlax_2024_games.csv")
    players_path = os.path.join(DATA_DIR, "wlax_2024_players.csv")

    write_csv(games_path, game_columns, games)
    write_csv(players_path, player_columns, players)

    # Quick sanity check against the known official season totals.
    total_goals_players = sum(p[player_columns.index("goals")] for p in players)
    total_assists_players = sum(p[player_columns.index("assists")] for p in players)
    total_points_players = sum(p[player_columns.index("points")] for p in players)
    total_goals_games = sum(g[game_columns.index("goals_for")] for g in games)
    total_against_games = sum(g[game_columns.index("goals_against")] for g in games)
    wins = sum(1 for g in games if g[game_columns.index("result")] == "W")
    losses = sum(1 for g in games if g[game_columns.index("result")] == "L")

    print("Wrote", games_path)
    print("Wrote", players_path)
    print()
    print("Sanity check against official totals:")
    print("  Games in file:", len(games), "(should be 22)")
    print("  Record:", wins, "-", losses, "(should be 16 - 6)")
    print("  Team goals from player rows:", total_goals_players, "(should be 335)")
    print("  Team assists from player rows:", total_assists_players, "(should be 150)")
    print("  Team points from player rows:", total_points_players, "(should be 485)")
    print("  Team goals from game rows:", total_goals_games, "(should be 335)")
    print("  Goals allowed from game rows:", total_against_games, "(should be 213)")


if __name__ == "__main__":
    main()