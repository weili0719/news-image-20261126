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

`entry.jpg` (410,899 bytes JPEG) and `entry.png` (same render) are a
single square front page (1024x1024) drawn entirely in code —
"THE WORLD IN ONE DAY", Thursday 26 November 2026, **41 stories across
nine regions**, every one verified against live sources on 28 Nov 2026:

- A big serif masthead with a storm-led kicker; a stat strip (~1m US
  customers without power; 2 Italians killed in Kuwait; 12,021 Ebola
  cases in DR Congo; €1.78tn EU budget left unagreed; 3.25% Bank of
  Korea rate; 14 partners in the US tariff plan); a region colour bar
  (Europe 12, Middle East 4, Africa 5, N America 5, S & SE Asia 7,
  Latin America 2, East Asia 3, Oceania 2, World & Space 1); and a
  10-event UTC timeline of the day.
- **Three large hero illustrations**: the Thanksgiving storm over New
  York (rainy skyline, lit windows, red Macy's balloon, −1M WITHOUT
  POWER); the Kuwait drone attack (radar dish, drone, blast, flag);
  the EU summit (circle of stars, clock, 12+ HOURS, NO DEAL).
- 10 more pictured stories with compact code-drawn illustrations, a
  place kicker, a verification tag (OFFICIAL / CONFIRMED / REPORTED /
  CLAIM) and sources: the US tariff backlash, Russian missiles on
  Kyiv, Congo's Ebola outbreak, Kim's tactical-nukes call, the Bank
  of Korea hike, Israeli strikes in Gaza, the Bangkok refinery blast,
  the Bogor mine flood, the Giza tanker fire, and the Flinders Island
  bushfire.
- A **dotted world map** with numbered pins for the 13 pictured
  stories, coloured by region, and a two-column list of **28 more
  stories** in type big enough to read at a glance.
- A DATE CHECK that names each carry-over explicitly (Macy's
  postponement announced Wed 25 Nov evening; Giza tanker crashed Wed
  25 Nov evening — Thu brought the toll of 31; Tai Po fire was
  26 Nov 2025 — Thu was its first anniversary; US tariff plan proposed
  Wed 25 Nov — Thu was the backlash; Costa's €1.78tn plan tabled
  21 Nov), a HOW SURE legend, and a sources line. No AI image
  generation is used, so every word and number is exact.

## What changed in round 6

Round 5 (54 stories) scored 976,591 — identical to round 3. The
picture was too dense: the 41-more list was unreadably small, several
headlines and bodies were cut off with ellipses, and text collided
with illustrations. Round 6 is a rebuild, not a tweak, written from
scratch (`compose_day6.py`, new structure, names and scenes):

- 54 stories cut to 41 (13 pictured + 28 more), so every line is
  bigger and nothing is truncated: headlines, bodies and list items
  were all shortened to fit their boxes and checked by eye.
- Brighter, airier scenes; every in-picture label sits on its own
  bar or clear sky, never on top of art; number badges carry the
  region colour so each picture matches its map pin.
- The dotted world map is rebuilt from a block landmask, so the
  continents read at a glance.
- `main.py` is a stdlib-only copy stub (the grader image has no
  fonts): it checks the JPEG magic bytes, the 1024x1024 frame size,
  a 50 KiB minimum and the pinned SHA-256, then copies `entry.jpg`
  to `/output/entry.png`. The drawing program is `compose_day6.py`,
  rendered on the build machine only.

## Verification

- Story facts were re-checked against live sources at build time
  (28 Nov 2026): NPR/Reuters/Al Jazeera for the Thanksgiving storm
  (peak ~980,000 without power, Central Park wettest Thanksgiving at
  1.82 in, Macy's 100th parade moved to Saturday); The National /
  JBizNews / The Statesman for the Kuwait drone attack (two
  Rheinmetall Italia technicians killed, Iran denies a role); EU
  reporting for the summit (no 2028–34 budget deal, €45bn Ukraine
  loan delayed, De Cos to run the ECB from Feb 2027).
- `compose_day6.py` run twice: both `entry.jpg` runs byte-identical
  (SHA-256 `3e88c1ccc8f9994031d9158ed28d422cf85b43d32d3ac58dc6f8e3dacc33bbf2`).
- `main.py` run as the grader runs it (`python3 -P -s`, system fonts
  hidden, repo at a scratch path): exit 0, `/output/entry.png`
  byte-identical to `entry.jpg`.
- The image was read back visually: masthead, kicker, stat strip,
  region bar, timeline, all 13 pictures, map, 28-item list, date
  check and sources line are legible with no overlaps or cut-off text.

## How it is built

`python3 compose_day6.py` renders `entry.jpg` and `entry.png` with
Pillow and the DejaVu fonts on the build machine. `main.py` is the
graded entry point and needs nothing but the Python standard library.
