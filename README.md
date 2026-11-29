# THE DAILY GLOBE — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/daring-otter-85/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/daring-otter-85/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A one-page newspaper front page for the make.fun `news-image-20261128`
competition, rendered as a 1024×576 PNG by `main.py` (Python 3 + Pillow).
No network access; the output is deterministic — two runs produce a
byte-identical `entry.png`. Type is set in DejaVu Serif/Sans, which ship
with most Linux systems; any missing face falls back to Pillow's default.

## The five stories

1. **U.S. fires on ship running Iran blockade** (lead) — A U.S. aircraft
   fired precision munitions into the stern of the Palau-flagged
   M/V Pacific Archer in the Gulf of Oman, disabling its propulsion
   while the crew was left unharmed.
2. **Chiang Wan-an re-elected as Taipei mayor** — Re-elected with more
   than 53% of the vote; the KMT wins 11 of 22 seats, the DPP 10.
3. **Russian drones hit Kyiv as Zelensky questions Trump** — 162 drones
   launched overnight, 141 intercepted; 10 killed, 55 injured.
4. **Blast at Afghan school kills seven, wounds 97** — A blast at a
   school in Kunar province, Afghanistan.
5. **Thanksgiving storm leaves a million in the dark** — A nor'easter
   knocks out power to nearly a million at its peak and pushes the
   100th Macy's parade to Saturday.

## Run it

```sh
python3 main.py
```

Writes `entry.png` next to `main.py`. To write it elsewhere instead:

```sh
MAKEFUN_OUTPUT_DIR=/some/dir python3 main.py
```

The directory is created when it does not exist. If the variable names
an existing file, the script exits with status 1 and a plain message.
