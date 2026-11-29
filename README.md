# Sum up 28 November's world news in one image

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/harryypotterzz/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/harryypotterzz/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Make.fun competition `news-image-20261128` — $100 prize pool.
Deadline: 30 November 2026, 07:00 WIB.
Bounty page: https://make.fun/bounty/news-image-20261128

## The image

A newspaper-style front page for **Saturday, 28 November 2026**, drawn
entirely in code (pure Python stdlib, no network, no image assets):

- **Lead story — Afghanistan:** an explosion at a depot beside a middle
  school in Asadabad, Kunar, kills seven students and injures more than
  90; officials blame negligence.
- **Taiwan:** local elections in 22 cities and counties, plus a vote on
  nuclear power, as 33 Chinese warplanes fly around the island.
- **Ukraine:** Russia says it downed 1,246 Ukrainian drones overnight;
  Kyiv offers a Black Sea ceasefire; Ukraine sank the Russian warship
  Merkury.
- **Gulf:** US forces disable the ship Pacific Archer in the Gulf of
  Oman; Saudi Arabia shoots down a Houthi missile aimed at Riyadh.
- **Australia:** Labor loses the Victoria state election after 12 years;
  Liberal Jess Wilson is set to become the first popularly elected
  woman premier.
- **Kenya:** doomsday cult leader Paul Mackenzie is convicted of the
  manslaughter of 123 followers in Shakahola forest.
- **Spain:** snap general election on Sunday; final polls put the
  conservative People's Party ahead of PM Sanchez's Socialists.
- **Also:** US stocks jump to their best week in over a year; the UN
  warns hunger will deepen in 16 countries; a Peruvian military
  helicopter crash kills 8.

Sources: Reuters, AP, BBC (cross-checked against One Turn's 28 Nov
2026 daily brief and the AP news summary of 28 Nov 2026).

## How it works

`main.py` (Python 3.13, stdlib only) draws the 1024x1024 PNG with a
small 5x7 bitmap font encoded in the file and a hand-written PNG
encoder (`zlib` + `struct`). It writes `/output/entry.png`
(or `$MAKEFUN_OUTPUT_DIR/entry.png`), clearing only the *contents* of
the output directory first — never the directory itself. Two runs
produce byte-identical output.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Verify

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out1 python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/out2 python3 main.py
sha256sum /tmp/out1/entry.png /tmp/out2/entry.png   # must match
python3 -c "from PIL import Image; print(Image.open('/tmp/out1/entry.png').size)"
```

Verified 29 Nov 2026: two runs byte-identical,
sha256 `7b0f3fccbf87ce88134f4076f723d57e181913d0c1373cd6dc7dee3eed8fe7f7`,
25,050 bytes, 1024x1024 PNG — also reproduced as user `nobody` from a
read-only copy.

## License

MIT — see `LICENSE`.
