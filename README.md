[![News](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b251-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b251-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

# THE WORLD IN ONE DAY — Thursday 26 November 2026

A one-day newspaper front page summing up the world's news of
Thursday 26 November 2026: 36 stories across six regions.

## The day in brief

- **Macy's 100th Thanksgiving parade postponed by storm** — the first
  weather postponement in the parade's history; gusts to 60 mph move
  it to Saturday 28 Nov, 08:30 ET.
- **IRGC claims two tankers hit by mines in Hormuz** — Tehran says a
  supertanker carrying over 2m barrels exploded north of Khasab; the
  claim is unverified, UKMTO confirmed a separate projectile blast.
- **Markets rebound as the tariff salvo lands soft** — STOXX +1.6%,
  MSCI +0.4% after the US tariff plan for 14 partners proves milder
  than feared.

Plus ten picture cards (Gaza, Kyiv, Bogor, Netanyahu, Kim Jong Un,
SpaceX Starmind, UK migration, Russia's military budget, the Bangkok
oil depot blast, the Germany synagogue plot), a dotted world map with
ten numbered pins, an ALSO column, and a red-bordered DATE CHECK box
listing five stories that are *not* 26 November news (COP31, Cairo
tanker, UK energy prices, Huawei, Belgium strike).

## How it is built

- `gen.py` draws `entry.png` at build time with Pillow (1024x1024,
  under 1 MiB). Scenes are drawn, not photographs.
- `main.py` is stdlib-only: it copies `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png` with `shutil.copyfile` and sets mode
  0644, then verifies the copy by SHA-256.
- Every story carries a C / R / CL tag (C = confirmed by 2+ outlets,
  R = reported by 1 outlet, CL = claim by one side, unverified) and
  its source.

## Sources

Reuters, AP, BBC, CNN, Al Jazeera, Kyiv Independent, ONS, UKMTO,
KCNA, NPR, 10things.news, Civitas Times, WORLD NOW.

## Run locally

```sh
python3 gen.py
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
