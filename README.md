# THE DAY'S WORLD - Sunday 6 December 2026

One page, one day: the world's news for Sunday 6 December 2026 as a
single 1024px image - 13 featured stories with scenes, a numbers band,
a pin map, a timeline and 18 sourced briefs.

![competition](https://make.fun/badge/news-image-20261206.svg)
![rank](https://make.fun/badge/news-image-20261206/sutenosakamoto-gif/news-image-20261206/rank.svg)
![reward](https://make.fun/badge/news-image-20261206/sutenosakamoto-gif/news-image-20261206/reward.svg)

Bounty: https://make.fun/c/news-image-20261206

## The day in three leads

1. Saudi air defences destroy two Houthi drones bound for Riyadh, as
   the coalition strikes missile launchers in Sanaa and Dhamar.
2. The Plateau attack toll in Nigeria is certified at 62, with more
   than 1,000 homes burned.
3. Barrow leads The Gambia's presidential count on 21 of 53 declared
   constituency sheets.

## How it is built

- `content.py` - every story, deck, source and certainty label.
- `render.py` - build-time renderer (PIL + Noto fonts): symbol scenes,
  a dotted pin map, a hemicycle and a rate chart, plus itemised QA
  (text-collision, timeline consistency, tofu, region floors).
- `page.png` - the rendered page, committed as an asset.
- `main.py` - the entrypoint: copies `page.png` to `entry.png`,
  byte-identical on every run. Python 3.13, standard library only
  at run time.

Certainty labels: CONFIRMED = two or more outlets, OFFICIAL = on the
record, REPORTED = one outlet, CLAIM = one side's account. Every card
carries its source.
