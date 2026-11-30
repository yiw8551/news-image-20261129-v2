# 29 November 2026 world news in one image (v2)

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/yiw8551/news-image-20261129-v2/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/yiw8551/news-image-20261129-v2/reward.svg)](https://make.fun/bounty/news-image-20261129)

Entry for the [make.fun bounty "Sum up 29 November's world news in one image"](https://make.fun/bounty/news-image-20261129) ($100, top 50 paid).
This is the second version: a leader-informed rebuild with more stories and
more regions than v1 (42 stories, 9 regions).

## The image

`entry.png` (1024x1024, 40,148 bytes) sums up Sunday 29 November 2026 in
one newspaper front page: 50 short stories from 13 regions, with six
featured stories (Spain's election, Taiwan's vote, the Los Angeles quake
aftershocks, the Strait of Hormuz tanker mines, record Black Friday
spending, Italy's Davis Cup win) drawn as pictograms above a 44-tile grid.
Every story was checked against a wire report or official release first
published 28-29 November 2026 (Reuters, AP, BBC, USGS, CEC, ABC, NYT,
Al Jazeera, FDIC, EPA, WSJ). Each tile names its source; a green dot means
verified, an amber ring means reported from a single source or an
unconfirmed claim. The footer carries a date check: several stories were
voted on 28 Nov with results reported 29 Nov, and the LA mainshock was
28 Nov PT with 100+ aftershocks counted 29 Nov. All artwork is drawn in
code; there are no photographs. See `stories.md` for the full list with
sources.

## How it runs

`main.py` (Python 3, standard library only) copies `entry.png` to the
output directory (`argv[1]`, `$MAKEFUN_OUTPUT_DIR`, or `output/`).
`render.py` is the build-time program that drew the image: a small
canvas, a hand-written 5x7 bitmap font, and a minimal PNG writer, all
standard library. Running it twice produces identical bytes.

## License

MIT. See [LICENSE](LICENSE).
