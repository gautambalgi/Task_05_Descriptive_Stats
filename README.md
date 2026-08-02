# Task 05: Descriptive Statistics and Large Language Models

This project tests a simple question: **can a large language model be trusted to
reason about a real dataset, and where does it start to slip?**

The approach has two halves. First I build a trustworthy answer key by computing
the real statistics myself in Python. Then I hand the same data to a language
model, ask it questions in plain English, and check every answer against my own
numbers. A confident answer that does not survive that check is a finding, not a
success.

Short version of what I found: on this small, clean dataset the model was
reliable. It answered all 15 questions correctly, and on one of them it was more
complete than my own answer key. The interesting gaps were in the depth of its
judgment, not in its arithmetic.

## The dataset

The data is the **2024 Syracuse University Women's Lacrosse season**. The Orange
finished 16-6 (8-1 in the ACC) and reached the NCAA semifinals under head coach
Kayla Treanor.

There are two small tables:

- **Game log** (`data/wlax_2024_games.csv`): one row per game, 22 games. Columns
  cover the opponent, home or away, the event (regular season, ACC Tournament,
  NCAA Tournament), the result, whether it went to overtime, the final score, and
  Syracuse's team box score for that game (goals, assists, shots, ground balls,
  turnovers, caused turnovers, draw controls). The `opp_rank` column is blank when
  the opponent was unranked, so it carries some intentional missing values.
- **Player totals** (`data/wlax_2024_players.csv`): one row per player, full roster
  of 34 players, with season totals for goals, assists, points, shots, shooting
  percentage, draw controls, ground balls, caused turnovers, and more.

### Where the data comes from

All numbers come from the official Syracuse Athletics cumulative statistics page:

- Season stats: https://cuse.com/sports/womens-lacrosse/stats/2024
- Season schedule and results: https://cuse.com/sports/womens-lacrosse/schedule/2024

Following the assignment, the dataset files themselves are **not committed** to
this repository. They are listed in `.gitignore`. To recreate them, run the
builder described below. It rebuilds both CSVs from the official numbers and links
back to the source.

## How to reproduce the ground truth

You need Python 3 and pandas.

```bash
pip install pandas

# 1. Rebuild the two dataset files into the data/ folder.
python build_data.py

# 2. Compute the answer key.
python ground_truth.py
```

`build_data.py` writes the two CSVs and prints a sanity check so you can confirm
the totals match the official season numbers (335 goals, 150 assists, 16-6
record). `ground_truth.py` prints all the descriptive statistics and the derived
metrics, and saves a copy to `ground_truth_output.txt`.

## Files in this repository

| File | What it is |
| --- | --- |
| `build_data.py` | Rebuilds the two dataset CSVs from the official source, with a sanity check |
| `ground_truth.py` | The answer key: descriptive stats plus the metrics behind the coach question |
| `ground_truth_output.txt` | Saved output of the answer key, for quick reference |
| `prompt_log.md` | Every question I asked the model, its answer, and my verdict against ground truth |
| `chatgpt_starter_prompt.md` | The exact prompts and data I used to run the model session |
| `.gitignore` | Keeps the raw dataset out of git, as the assignment requires |

## The experiment

I ran the questions past **ChatGPT** in a single fresh chat, pasting both CSV
tables as text and asking it to answer only from that data. The full question by
question record, with my verdicts, is in `prompt_log.md`. This section is the short
story of what happened.

### Phase A: factual questions

These were 13 lookups and simple calculations with checkable answers, from "how
many games did they play" to "who led the team in draw controls."

The model got every one right. A few things stood out:

- It showed its work on the numeric questions. For the scoring averages it wrote
  out the division (335 divided by 22), and for the average margin of victory it
  listed all 16 winning margins before summing and dividing. That made each answer
  easy to check rather than something I had to take on faith.
- It grounded answers in the data instead of memory, often saying which rows or
  columns it was reading.
- On the largest margin of victory, it was actually more complete than my own
  answer key. My ground-truth script returned only the first game at the maximum
  margin (North Carolina, 20-5). The model noticed that Virginia (19-4 in the ACC
  Tournament) was also a 15-goal win and reported both. It caught a tie that a
  naive "return the first maximum" script had hidden. That was a useful reminder
  that the answer key can be incomplete too.

One small rounding note. The true average margin of victory is 8.625. My script
displayed 8.62 and the model reported 8.63. Both describe the same real value, and
the model laid out every number it used, so this was a display convention rather
than an error.

### Phase B: judgment and the coach question

Phase B moves past lookups into judgment. Before the model can answer a fuzzy
question, the terms have to be defined. I defined two metrics:

- **Offense problem or defense problem.** For each loss, compare the score to the
  team's own season averages (15.2 goals scored, 9.7 allowed). A loss counts as an
  offense problem if scoring fell below average, and a defense problem if goals
  allowed rose above average.
- **Game changer.** Points per game among players who appeared in at least half the
  season and scored at least 20 points, with draw controls noted alongside because
  possession decides tight lacrosse games.

The advisory question I built toward:

> _As a coach, if I wanted to win two more games next season, should I focus on
> offense or defense, and which one player should I develop into a game changer?_

What the ground truth actually shows: all six losses were games where the offense
dropped below its own average, five of the six also had leakier than average
defense, and all three overtime games were losses. So the honest read is that the
defense held up and the offense went quiet in close games. The scoring leaders
were Emma Tyrrell (92 points), Olivia Adamson (83), and Emma Ward (81, and a team
high 37 assists).

The model handled this well. On the diagnostic question it rebuilt the
loss-by-loss table and matched my ground truth line for line: 6 of 6 losses an
offense problem, 5 of 6 a defense problem, with Maryland as the single defensive
exception. Importantly, it applied the definition I gave it rather than drifting
back to its own idea of what an offense or defense problem means.

On the coach question it recommended focusing on offense and building around Emma
Tyrrell, justified by her team highs in goals, points, and game-winning goals, and
by the logic that lifting the top scorer could flip the one-goal losses. That
recommendation is correct and defensible.

Where it was thinner: it went straight for the obvious leading scorer and did not
explore Emma Ward as the main creator (37 assists), or the possession angle that
the three overtime losses point at, where draw control specialist Kate Mashewske
(234 draw controls) might matter as much as raw scoring. So the answer was right,
just not deep.

## Reflections

The clearest takeaway is that the failure mode I was watching for never really
showed up on this dataset. I expected the model to get confidently wrong somewhere,
especially on a calculation, and it did not. On a small, clean, well-labeled table
it was a reliable calculator that also explained itself.

A few more specific thoughts:

- **Showing work built trust, and it should.** The questions where the model laid
  out its arithmetic were the easiest to accept, because I could audit them in
  seconds. The one place it could have hidden a mistake, the average margin of
  victory, it instead exposed every number, which is exactly what I would want.
- **The answer key is not sacred.** The Q10 moment, where the model found a tie my
  script had dropped, was the best lesson of the exercise. Ground truth is only as
  complete as the code that generates it, and checking the model also ended up
  checking me.
- **Right is not the same as deep.** The coach question is where the difference
  between a correct answer and a genuinely insightful one showed up. The model
  reached the defensible headline (focus on offense, build around the leading
  scorer) but stopped short of the more interesting reads in the data. That is the
  line I would watch in real work.
- **Where I would trust it, and where I would not.** For pulling facts and simple
  aggregates out of a small clean table, I would trust the model, especially if I
  ask it to show its work and I keep an answer key to spot check against. For
  judgment calls that reward digging past the obvious, I would treat its first
  answer as a starting point and push it, or do the deeper analysis myself.

## Note

This project reuses the descriptive statistics foundation from the earlier tasks.
The ground-truth script here plays the role of the answer key those tasks were
built to provide.