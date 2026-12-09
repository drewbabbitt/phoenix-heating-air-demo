# Phoenix Heating & Air — demo site

Demo website for Phoenix Heating & Air (Ceres, CA), designed and built by Drew Babbitt.
Not the live business site; pages are marked `noindex` and `robots.txt` blocks crawlers.

Live demo: https://drewb-it.com/phoenix-heating-air-demo/

## Build

```sh
python3 src/build.py      # writes the static site to docs/ (served by GitHub Pages)
```

- `parts/` — home page sections (each with its own CSS, markup and script)
- `src/data/services.json`, `src/data/towns.json` — content for the 8 service and 14 town pages
- `src/pages.css` — shared styles for inner pages; `src/site.js` — mobile menu
- Set `SITE_BASE=/` when building for the real domain.

## Not wired yet (later phase)
- Booking and estimate forms are front-end only (no email/SMS/scheduling backend)
- Google reviews feed, analytics, call tracking
