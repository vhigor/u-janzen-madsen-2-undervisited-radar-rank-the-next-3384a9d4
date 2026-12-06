# Undervisited Radar

[![u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/vhigor/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/vhigor/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/c/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Reads one snapshot of game records and ranks the games under 25,000 visits
likeliest to pass 100,000 visits within 30 days. The forecaster removes
one-day spikes, estimates each game's growth from robust medians of its
daily visits, lets growth persist longer for games whose favorites share
and session length show staying power, adjusts for the whole platform's
drift measured on established games, and projects 30 days ahead. Only
games projected near or past 100,000 visits are listed, and a weak,
drifting-down platform week produces an empty list.

`main.py` reads `/input/<id>.in` and writes `/output/<id>.out`.
