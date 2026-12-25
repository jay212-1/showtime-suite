# Showtime Suite website

The website of the Showtime Suite (GitHub Pages, served from `main`).

- `site.json` – the texts: name, colour (`on` is the text colour on top of it), tagline, features,
  needs, the descriptions of the screenshots (`shots`) and the rules for the release files
  (the same as in the launcher's `apps.json`).
- `icons.json` – the symbols, drawn after those in the apps.
- `python3 build.py` – writes `index.html` and `<app>/index.html`. Do not edit those by hand;
  commit the result.
- `img/<app>.png` – icons; `img/<app>-1.png`, `-2.png`, … – screenshots with demo data, shown in
  that order. Each needs its description in `shots`, or the build stops. The start page shows `-1`.
- `style.css` – the look of the apps: the same surfaces, colours and symbol buttons.
- `downloads.js` – the download buttons read the releases of each app from GitHub in the browser
  and take the newest file for each system, so a new release needs no change here. Without an
  answer from GitHub they open the release page.

Preview: `python3 -m http.server --directory .` and open http://localhost:8000.
