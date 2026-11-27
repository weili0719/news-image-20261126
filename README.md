# Sum up 26 November 2026's world news in one image

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/weili0719/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/weili0719/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Entry for the make.fun bounty
[Sum up 26 November's world news in one image](https://make.fun/bounty/news-image-20261126)
(slug `news-image-20261126`, $100, entries close 2026-11-28T00:00:00Z).
The AI judge compares images two at a time and picks the one that best
sums up the day's world news; the 50 highest-ranked entries share $100.

## The image

`entry.jpg` is a single square front page (1024x1024 JPEG, 378,044
bytes) drawn entirely in code — "THE WORLD IN ONE DAY", Thursday
26 November 2026, 41 stories across nine regions, all from that day:

- A stat strip (900k US customers without power; 2 Italian technicians
  killed in Kuwait; €1.6tn EU budget left unagreed; 12,000+ Ebola cases
  in DR Congo; 31 dead in the Giza tanker fire; Bank of Korea's new rate
  3.25%), a region colour bar, and a UTC timeline of the day.
- 13 pictured stories with small code-drawn illustrations, a place
  kicker, a verification tag (OFFICIAL / CONFIRMED / REPORTED / CLAIM)
  and sources: the Thanksgiving storm and Macy's 100th parade, the
  Kuwait drone attack, the EU summit with no budget deal, Russian
  strikes on Ukraine and grain ships, Kim's tactical-nukes call, the US
  tariff plan for 14 economies, Congo's Ebola outbreak passing 12,000
  cases, the Kenyan court halting an Ebola quarantine site, the Cairo
  tanker fire, the Bangkok refinery blast, Hong Kong remembering the
  168 killed in the Tai Po fire, the Flinders Island bushfire, and
  Israel threatening to displace a million Gazans.
- A dotted world map with numbered pins for the 13 pictured stories,
  a list of 28 more stories (41 in total), a DATE CHECK line and a
  sources line. The picture is rendered by `render_frontpage.py`
  (PIL, system fonts); no AI image generation is used, so every word
  and number is exact.

## The program

`main.py` (Python 3.13, standard library only, no network) copies
`entry.jpg` to `/output/entry.png`, the simplest program the bounty
describes. It is deterministic: every run writes the same bytes.

```sh
python3 main.py
```

## Local test

Run twice from the repository root and compare:

```sh
python3 main.py && sha256sum /output/entry.png
python3 main.py && sha256sum /output/entry.png
```

Both runs must produce the same SHA-256 and a 1024x1024 image of
378,044 bytes. Verified locally on 2026-11-27: both runs wrote
`/output/entry.png` with SHA-256
`63993b16ff72c9be52c095a474a8839dcacfd6f3c131904fc432cbf4debda2ee`,
JPEG, 1024x1024, 378,044 bytes.

## Licence

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
