# The World Today — 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/kizu-gatekeeper/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/kizu-gatekeeper/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper-style front page that sums up the world's news of
Thursday 3 December 2026 in one 1024x1024 image.

The lead story is the Russian strikes on Ukraine that killed at least
25 people and damaged the German embassy in Kyiv. Ten more stories
cover the US Senate passing the Epstein files bill, Rubio's warning
that the Ukraine war could spread, Nvidia's chief facing Congress
over chips reaching China, Kim and Xi pledging closer ties, the Pope
condemning attacks on West Bank churches, Houthi missile debris
injuring four in Riyadh, a record storm flooding California, unrest
in Papua, 41 elephants found dead in Botswana, and Ebola vaccine
trials beginning in Congo. A strip at the foot adds five more items
from the day. Every story happened, or was first reported, on
3 December 2026.

## How it is made

`main.py` draws the whole front page with the Python standard library
only — an embedded 5x7 bitmap font, a small canvas, and a hand-written
PNG encoder. No network, no randomness, no timestamps: every run
writes the same bytes.

## Run it

```sh
python3 main.py
```

Writes `entry.png` (1024x1024, under 1 MiB) to the directory named by
`MAKEFUN_OUTPUT_DIR`, or to the current directory when that variable
is unset.

<sub>Entered on [make.fun](https://make.fun/?ref=xhekm2zm&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
