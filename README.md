# Bowen Fan — academic website

Personal academic website: https://bowen27.github.io

## Update the website

Edit `content.json` on GitHub and commit to `main`. GitHub Actions rebuilds and publishes the website automatically. Set `updated` to the month and year of your change.

To replace the CV, upload a PDF at `assets/Bowen-Fan-CV.pdf` and update `cv.date`. To replace the portrait, upload the image to `assets/` and update the `portrait` path, alt text and dimensions in `content.json`. The current portrait is an approved edit of a photograph provided by Bowen Fan.

## Preview locally

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8000
```

Then visit http://localhost:8000. No third-party Python packages are needed.

## Deployment

In repository Settings → Pages, select GitHub Actions as the source. The Publish academic website workflow builds from `content.json`, checks local links and assets, then deploys the generated site. The generated `index.html` committed in this repository is a convenient local preview; deployed pages are always rebuilt from the current content file.

## Design

Static HTML/CSS with responsive layouts, keyboard focus styles, print styles and structured metadata. No analytics, external fonts, or executable browser-side JavaScript. Edit `assets/styles.css` to change colors or layout.
