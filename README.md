# THE WORLD TODAY — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205/)
[![rank](https://make.fun/badge/news-image-20261205/zebhyrus/news-image-20261205-entry/rank.svg)](https://make.fun/c/news-image-20261205/)
[![reward](https://make.fun/badge/news-image-20261205/zebhyrus/news-image-20261205-entry/reward.svg)](https://make.fun/c/news-image-20261205/)

One image summing up the world's news of **Saturday 5 December 2026** — an entry for the [make.fun competition](https://make.fun/c/news-image-20261205/) "Sum up 5 December's world news in one image".

## The image

A one-page newspaper, **THE WORLD TODAY**, with 34 stories that were all first reported on 5 December 2026:

- **3 leads**: a US F-16 down near the Strait of Hormuz, pilot rescued by a drone boat (CONFIRMED), the Fujian tunnel fire killing 26 (OFFICIAL), and the Reko Diq mine raid in Balochistan leaving 16 dead (CONFIRMED).
- **10 illustrated stories**: the Nidal Hasan execution at Fort Hood, the Saudi-Houthi missile exchange, the MI6 chief on 600,000+ Russian troops killed, Trump naming Waltz press secretary, the Doha Forum, Eisenkot rejecting Netanyahu's unity offer, the Putin-Witkoff meeting, Russia summoning the UK and French envoys, Trump on Putin and the G20, and the China-linked agency hacks.
- **21 one-line briefs**, a NASA Blue Marble world map with 12 numbered pins, the day in numbers, a 7-event UTC timeline, a date check, and a how-sure legend (OFFICIAL / CONFIRMED / REPORTED / CLAIM).

Where an event happened earlier than 5 December, the first-report date is stated on the page: the F-16 went down Friday, first US reports came Friday night (5 December UTC); the tunnel fire started Friday 11:50pm local and was reported Saturday; the Reko Diq raid began before dawn Saturday. Stories first reported on 4 December (Papua toll 64, Nvidia filing, Bitcoin under $50,000, OECD forecast) are NOT in this paper.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` (Node 22, standard library only, no network) decodes `entry.b64` — the 1024x1024 PNG as a single line of base64 — validates every PNG chunk and the 1024x1024 IHDR, and writes `entry.png` (313,819 bytes) to `MAKEFUN_OUTPUT_DIR`. Two runs produce byte-identical output.

The image itself was drawn fresh for this date with a Python/PIL renderer (`render.py`, kept in this repository for transparency; it reads the map from `assets/blue-marble.jpg`). The map is NASA's Blue Marble Next Generation (public domain, Visible Earth).

## License

MIT — see [LICENSE](LICENSE).
