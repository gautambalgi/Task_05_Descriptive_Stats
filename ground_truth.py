"""
ground_truth.py

This is the answer key for the project. It reads the two dataset files and
computes the real numbers, the ones I trust because I generated them myself.
When the language model answers a question later, I check its answer against
what this script prints.

The script does four things:
  1. Basic shape and quality of each table (rows, columns, missing values).
  2. Standard descriptive statistics for the numeric columns
     (count, mean, min, max, standard deviation, median).
  3. Frequency counts for the categorical columns.
  4. The specific answers I need for the factual questions (Phase A) and the
     derived metrics behind the coach question (Phase B).

Run it with:  python ground_truth.py
It prints everything to the screen and also saves a copy to
ground_truth_output.txt so the answer key lives in the repo as a plain file.

Requirements: pandas. Install with  pip install pandas
"""

import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
GAMES_CSV = os.path.join(DATA_DIR, "wlax_2024_games.csv")
PLAYERS_CSV = os.path.join(DATA_DIR, "wlax_2024_players.csv")

# Collect everything we print so we can also save it to a file at the end.
lines = []


def out(text=""):
    print(text)
    lines.append(str(text))


def section(title):
    out()
    out("=" * 70)
    out(title)
    out("=" * 70)


def describe_numeric(df, columns):
    """Print count, mean, min, max, standard deviation, and median."""
    for col in columns:
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(s) == 0:
            out(f"  {col:20s}  no numeric values")
            continue
        out(
            f"  {col:20s}  "
            f"count={s.count():>3}  "
            f"mean={s.mean():8.2f}  "
            f"min={s.min():7.2f}  "
            f"max={s.max():7.2f}  "
            f"std={s.std():7.2f}  "
            f"median={s.median():7.2f}"
        )


def describe_categorical(df, columns):
    """Print unique count, most common value, and the full frequency table."""
    for col in columns:
        s = df[col].astype("object")
        non_null = s.dropna()
        non_null = non_null[non_null.astype(str).str.len() > 0]
        counts = non_null.value_counts()
        out(f"  {col}:")
        out(f"    non-null values: {len(non_null)}")
        out(f"    unique values:   {counts.shape[0]}")
        if not counts.empty:
            top_value = counts.index[0]
            out(f"    most frequent:   {top_value} ({counts.iloc[0]} times)")
            for value, n in counts.items():
                out(f"       {str(value):16s} {n}")
        out()


def main():
    games = pd.read_csv(GAMES_CSV)
    players = pd.read_csv(PLAYERS_CSV)

    # A derived column we use a lot: goal margin for each game.
    games["margin"] = games["goals_for"] - games["goals_against"]
    games["combined_score"] = games["goals_for"] + games["goals_against"]

    # -------------------------------------------------------------------
    section("DATASET 1: GAME LOG  (data/wlax_2024_games.csv)")
    out(f"Shape: {games.shape[0]} rows, {games.shape[1]} columns")
    out()
    out("Columns and detected types:")
    for col, dtype in games.dtypes.items():
        out(f"  {col:20s} {dtype}")
    out()
    out("Missing values per column:")
    for col in games.columns:
        missing = games[col].isna().sum()
        if missing:
            out(f"  {col:20s} {missing}")
    out("  (opp_rank is blank whenever the opponent was unranked)")

    numeric_game_cols = [
        "goals_for", "goals_against", "margin", "combined_score",
        "goals", "assists", "points", "shots", "shot_pct", "sog", "sog_pct",
        "ground_balls", "turnovers", "caused_turnovers", "draw_controls",
    ]
    section("Descriptive statistics: game log numeric columns")
    describe_numeric(games, numeric_game_cols)

    section("Frequency counts: game log categorical columns")
    describe_categorical(games, ["home_away", "event", "result", "overtime", "opponent"])

    # -------------------------------------------------------------------
    section("DATASET 2: PLAYER TOTALS  (data/wlax_2024_players.csv)")
    out(f"Shape: {players.shape[0]} rows, {players.shape[1]} columns")
    out()
    out("Missing values per column:")
    any_missing = False
    for col in players.columns:
        missing = players[col].isna().sum()
        if missing:
            out(f"  {col:20s} {missing}")
            any_missing = True
    if not any_missing:
        out("  none")

    numeric_player_cols = [
        "gp", "gs", "goals", "assists", "points", "shots", "sog",
        "gwg", "ground_balls", "turnovers", "caused_turnovers", "draw_controls", "fouls",
    ]
    section("Descriptive statistics: player numeric columns")
    describe_numeric(players, numeric_player_cols)

    # -------------------------------------------------------------------
    # PHASE A: factual answers with unambiguous, checkable values
    # -------------------------------------------------------------------
    section("PHASE A ANSWER KEY: factual questions")

    wins = games[games["result"] == "W"]
    losses = games[games["result"] == "L"]

    out(f"Games played: {len(games)}")
    out(f"Overall record: {len(wins)} wins, {len(losses)} losses")
    out()

    for label, subset in [
        ("Home", games[games["home_away"] == "Home"]),
        ("Away", games[games["home_away"] == "Away"]),
        ("Neutral", games[games["home_away"] == "Neutral"]),
    ]:
        w = (subset["result"] == "W").sum()
        l = (subset["result"] == "L").sum()
        out(f"{label} record: {w} - {l}")
    out()

    ot_games = games[games["overtime"] == "Y"]
    ot_w = (ot_games["result"] == "W").sum()
    ot_l = (ot_games["result"] == "L").sum()
    out(f"Overtime games: {len(ot_games)}  (record {ot_w} - {ot_l})")
    out("  Overtime opponents: " + ", ".join(ot_games["opponent"].tolist()))
    out()

    out(f"Total goals scored: {games['goals_for'].sum()}")
    out(f"Total goals allowed: {games['goals_against'].sum()}")
    out(f"Average goals scored per game: {games['goals_for'].mean():.2f}")
    out(f"Average goals allowed per game: {games['goals_against'].mean():.2f}")
    out(f"Average margin of victory in wins: {wins['margin'].mean():.2f}")
    out(f"Average margin in losses: {losses['margin'].mean():.2f}")
    out()

    biggest_win = games.loc[games["margin"].idxmax()]
    worst_loss = games.loc[games["margin"].idxmin()]
    highest_combined = games.loc[games["combined_score"].idxmax()]
    out(f"Biggest win: vs {biggest_win['opponent']} "
        f"{biggest_win['goals_for']}-{biggest_win['goals_against']} "
        f"(margin {biggest_win['margin']})")
    out(f"Worst loss: vs {worst_loss['opponent']} "
        f"{worst_loss['goals_for']}-{worst_loss['goals_against']} "
        f"(margin {worst_loss['margin']})")
    out(f"Highest combined score game: vs {highest_combined['opponent']} "
        f"{highest_combined['goals_for']}-{highest_combined['goals_against']} "
        f"(combined {highest_combined['combined_score']})")
    out()

    top_goals = players.loc[players["goals"].idxmax()]
    top_assists = players.loc[players["assists"].idxmax()]
    top_points = players.loc[players["points"].idxmax()]
    top_draws = players.loc[players["draw_controls"].idxmax()]
    out(f"Most goals: {top_goals['player']} ({top_goals['goals']})")
    out(f"Most assists: {top_assists['player']} ({top_assists['assists']})")
    out(f"Most points: {top_points['player']} ({top_points['points']})")
    out(f"Most draw controls: {top_draws['player']} ({top_draws['draw_controls']})")
    out()
    out("Top 5 scorers by points:")
    for _, r in players.sort_values("points", ascending=False).head(5).iterrows():
        out(f"  {r['player']:20s} {r['points']:3d} pts "
            f"({r['goals']} g, {r['assists']} a) in {r['gp']} games")

    # -------------------------------------------------------------------
    # PHASE B: derived metrics behind the coach question
    # -------------------------------------------------------------------
    section("PHASE B ANSWER KEY: metrics for the coach question")

    out("Metric 1: was each loss an offense problem or a defense problem?")
    out("Definition: compare each loss to the team's season averages.")
    out(f"  Season average goals scored: {games['goals_for'].mean():.2f}")
    out(f"  Season average goals allowed: {games['goals_against'].mean():.2f}")
    out()
    avg_for = games["goals_for"].mean()
    avg_against = games["goals_against"].mean()
    offense_problem = 0
    defense_problem = 0
    for _, r in losses.iterrows():
        below_avg_offense = r["goals_for"] < avg_for
        above_avg_defense = r["goals_against"] > avg_against
        tags = []
        if below_avg_offense:
            tags.append("offense below average")
            offense_problem += 1
        if above_avg_defense:
            tags.append("defense above average (leaky)")
            defense_problem += 1
        out(f"  Loss vs {r['opponent']:16s} {r['goals_for']}-{r['goals_against']}: "
            + "; ".join(tags))
    out()
    out(f"  Losses where offense was below its own average: {offense_problem} of {len(losses)}")
    out(f"  Losses where defense was leakier than average: {defense_problem} of {len(losses)}")
    out()
    out("  Read: in most losses the offense went quiet rather than the defense")
    out("  collapsing. The scoring dropped well below its own normal level.")
    out("  Three of the six losses were one-goal overtime games, which points at")
    out("  finishing and possession in tight games rather than a broken defense.")
    out()

    out("Metric 2: who is the game changer to build around?")
    out("Definition: points per game among players who appeared in at least half")
    out("the season (11 or more games) and scored at least 20 points. Draw")
    out("controls are listed alongside because possession is decisive in lacrosse.")
    out()
    contributors = players[(players["gp"] >= 11) & (players["points"] >= 20)].copy()
    contributors["ppg"] = contributors["points"] / contributors["gp"]
    contributors = contributors.sort_values("ppg", ascending=False)
    for _, r in contributors.iterrows():
        out(f"  {r['player']:20s} {r['ppg']:4.2f} pts/game "
            f"({r['points']} pts in {r['gp']} gp, {r['draw_controls']} draw controls)")
    out()
    best = contributors.iloc[0]
    out(f"  Highest scoring rate: {best['player']} at {best['ppg']:.2f} points per game.")
    out("  Emma Ward is worth a special look too: she led the team in assists (37),")
    out("  so she is the main creator, not just a finisher.")

    # -------------------------------------------------------------------
    with open(os.path.join(os.path.dirname(__file__), "ground_truth_output.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    out()
    out("Saved a copy of this answer key to ground_truth_output.txt")


if __name__ == "__main__":
    main()
