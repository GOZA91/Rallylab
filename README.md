# RallyLab — TT Elite Recovery Research

RallyLab analyzes historical TT Elite best-of-five set scores for Set 2 bounce-back, Set 3 survival after trailing 0–2, and 3–0 sweep risk.

## Website

Open `index.html` with GitHub Pages after enabling Pages in repository settings. This is a static website, not an automated betting system.

## Historical data

The included initial historical snapshot comprises 224 sourced match results. This is not complete coverage of the league. The dashboard can import new CSV/JSON records, validate set scores, and skip exact duplicates. Historical rates from small samples are unreliable.

## Weekly update

The GitHub Actions workflow is scheduled for Mondays at 12:10 UTC. It can merge completed matches from an *authorized* HTTPS feed configured as the repository secret `RALLYLAB_FEED_URL`, optionally with `RALLYLAB_FEED_API_KEY`, or from CSV/JSON files placed in `inbox/`.

**Important:** Without a configured feed or inbox file, the workflow cannot discover any new match results. Running the workflow does not establish that an external data source is connected.

All feed credentials must be stored as repository secrets; never place them in public HTML, JSON, or commits.

## Limitations

- Public GitHub Pages is visible to anyone.
- The page and its historical records are for research only and do not place bets.
- The site's local imports are saved in the same browser, not synced across devices.
- The scheduled workflow is not guaranteed to run at an exact minute.
