---
layout: project
title: NBA Fantasy Streaming Assistant
description: A local app that forecasts player availability and fantasy points, then plans a week of pickups around lineup slots, schedules, and add limits.
technologies: Python, Streamlit, FastAPI, SQLite, scikit-learn, PyTorch, SciPy
image: /assets/images/nba-streamer-cover.jpg
cover: /assets/images/covers/nba-streaming.jpg
imagealt: Demo screen showing a recommended add and drop for a simulated ESPN fantasy league
---

## The decision

In fantasy basketball, a free agent is valuable only on days when they can actually start. A player with a lower average can be the better pickup if they play on an open day. I built this local app with AI coding assistance to answer who to add, who to drop, and when to make the move. It reads ESPN league data in read-only mode. The demo uses historical box scores and a simulated league. [View the full demo screen]({{ '/assets/images/nba-streamer-demo.png' | relative_url }}).

## From player data to a weekly plan

1. **Build the inputs.** A SQLite pipeline brings together historical box scores, game schedules, and parsed NBA injury reports. Features use information available as of each prediction date to prevent future games from leaking into training.
2. **Forecast points and availability.** The app estimates how many points a player scores when active and how likely they are to play. It uses these estimates to value each scheduled game.
3. **Plan around legal lineups.** A mixed-integer optimizer chooses adds, drops, and starters across the week. It accounts for open roster slots, position eligibility, and the weekly add limit. Streamlit shows the next move and its projected value, with FastAPI exposing the same recommendation logic.

## Evaluation

On **26,063 held-out player-games** from the 2025–26 season, the in-app ridge and neural-network ensemble averaged **11.50 fantasy points of absolute error** per game. The season-average baseline missed by **12.03**. In a separate availability test, adding the day's injury report brought log loss down to **0.252**, compared with **0.483** for a baseline based on how often the player had played recently.

To evaluate the decisions, the project simulated 10-team points leagues with four weekly adds on three seasons of real box scores. Weekly planning gained **353 points per week** over leaving the roster alone. The strongest one-swap-at-a-time strategy gained **305** against the same baseline. That is a **48-point weekly advantage** in the simulated leagues, with a 95% confidence interval of 36 to 59 points.

## Working through a solver hang

On Windows, a test process finished its assertions and then kept spinning. A small reproducer isolated the interaction between short-lived app threads and the HiGHS worker pool. The project configured the solver to run on one thread, then checked that the resulting plans matched the original implementation on **300 randomized optimization problems**. A child-process regression test now catches the failure with a timeout so the full suite can finish.
