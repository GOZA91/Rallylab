# RallyLab — TT Elite Recovery Research

A static TT Elite historical-data dashboard built around **Set 2 bounce-back**, **Set 3 recovery when down 0–2**, and **3–0 sweep risk**.

## Publish the website

1. Open [Repository settings → Pages](https://github.com/GOZA91/Rallylab/settings/pages).
2. Under **Build and deployment → Source**, choose **GitHub Actions**.
3. Open [Actions](https://github.com/GOZA91/Rallylab/actions) and select **RallyLab site and weekly data**. Use **Run workflow** if a deployment has not yet started.
4. After deployment succeeds, the public site should be at **https://goza91.github.io/Rallylab/**.

The site is public and does not need a custom domain.

## Included historical results

The initial snapshot in `updates/latest.json` contains 224 sourced best-of-five match results. This is a limited research sample, *not complete TT Elite coverage*. The dashboard includes a local browser database, set-by-set research, and importing new results. Local manual imports are not synced to other browsers.

## Weekly refresh

The GitHub Actions workflow `.github/workflows/weekly-data.yml` runs every Monday at **12:10 UTC** (6:10 AM CST / 7:10 AM CDT) and also on pushes and manual dispatch. It:

- validates complete set scores,
- merges and deduplicates results,
- commits an updated `updates/latest.json` if changes exist, and
- deploys the current site and results to GitHub Pages.

**A weekly schedule alone cannot obtain scores.** To ingest fresh records, you must first provide an **authorized** match-result export using either:

- repository secret `RALLYLAB_FEED_URL` (an HTTPS endpoint returning RallyLab-compatible CSV/JSON), optionally secret `RALLYLAB_FEED_API_KEY` for providers accepting an `x-api-key` header, or
- a new weekly CSV/JSON file in `inbox/` (format shown by `weekly_csv_template.csv`).

Do not put API credentials in a public file. A normal HTML scores website is not compatible with the importer. The updater will not scrape websites automatically.

## Important notes

- The research statistics are not proven predictors; small sample sizes can mislead.
- The website does not place bets.
- Source licensing, a dependable feed and provider-specific field mapping still need to be confirmed.
- GitHub scheduled jobs may start later than their nominal time.
