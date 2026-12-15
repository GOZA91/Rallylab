# RallyLab — TT Elite & Czech Liga Pro Research

A public, mobile-friendly table-tennis research dashboard built around **Set 2 recovery after losing Set 1**, **Set 3 survival while trailing 0–2**, and **3–0 sweep history**.

**Live site:** https://goza91.github.io/Rallylab/

## Historical data

The current starter snapshot is **305 complete, sourced matches**:

| League | Imported records | Dates included |
| --- | ---: | --- |
| TT Elite Series (Poland) | 224 | March–December 2026 |
| Czech Liga Pro (Czech Republic) | 81 | Dec 12, 14 & 15, 2026 |

Czech sources: [Table Tennis Totals](https://tabletennistotals.com/leagues/czech-liga-pro) and [PongData Dec 12](https://pongdata.com/players/results/czech/2026-12-12?view=results) / [Dec 14](https://pongdata.com/players/results/czech/2026-12-14). The individual Czech seed records, scores and source links are in `data/czech_initial.json`.

The downloadable data snapshot is `updates/latest.json`. This is a **limited sample**, not the entire archive or a live schedule. Many head-to-head pairings still have fewer than five recorded matches. League-wide summary percentages from external websites are not treated as player-level probabilities and are not substituted for actual set scores.

**League separation:** every stored record now has a `league` value. The matchup board filters by league, and both the browser and the weekly importer keep league-specific matchup histories isolated.

## Using the site

Open RallyLab, use the **Both leagues** dropdown to select TT Elite or Czech Liga Pro, then tap a historical pairing. On the **Set 1 branches** tab, inspect each player's actual bounce-back count, 0–2 survival count, and sweep vulnerability. The **H2H ledger** shows individual scores and source links. The **Live decision** tool is for manual entry; it does not track live sports or place bets.

## Importing large private CSV archives (2023 Czech Liga Pro)

Use the public website's **Import results** control to select the user's converted, date-free `Czech_Liga_Pro_2023_RallyLab_Template.csv` file. The site now validates the file, deduplicates records, indexes head-to-head matches, and stores imported results **privately in the importing browser using IndexedDB**, avoiding localStorage's small data quota.

The Bet-Done historical source file is **not committed to this public repository**. Bet-Done's terms describe personal noncommercial download use; redistributing or publishing the full dataset to the public Pages site would require applicable permission. The user is responsible for retaining personal-use permissions and complying with source terms.

A private import appears only on the browser and device where it was selected. To use it on another device, import the CSV there too. Clearing browser site data removes private imports. If the import fails due to storage restrictions or an unsupported browser, nothing is uploaded publicly. **Last 10/20 H2H** does not reliably represent recent matches for undated imported records.

## Weekly history updates

The GitHub Actions workflow at `.github/workflows/weekly-data.yml` is scheduled **Mondays at 12:10 UTC** (6:10 AM CST / 7:10 AM CDT). It also deploys on main-branch updates and can be triggered manually.

To import fresh set-by-set results each week, use one of these methods:

- **Authorized feed:** set repository secret `RALLYLAB_FEED_URL` for a mixed/TT Elite CSV or JSON feed and/or `RALLYLAB_CZECH_FEED_URL` for a separate Czech feed. Optional `RALLYLAB_FEED_API_KEY` and `RALLYLAB_CZECH_FEED_API_KEY` are supported for providers accepting `x-api-key`.
- **Manual CSV/JSON:** put a permitted weekly export in `inbox/`. Use `weekly_csv_template.csv`; the `league` column must be **TT Elite Series** or **Czech Liga Pro**. Older files without that column are treated as TT Elite for compatibility.

The CSV template intentionally **has no Date column**. Undated imports are allowed and shown as **Date unknown** in the head-to-head ledger. Dates already in the historical database are preserved. Because matches without dates cannot be chronologically ordered, the **Last 10/Last 20** options may not reflect actual recency for undated records; matching players with identical undated set scores may also be treated as duplicates.

When the workflow runs, it checks complete best-of-five set scores, removes exact duplicates, commits any new data and deploys the current website.

**No feed is connected yet.** A scheduled job alone cannot discover new results. Sources must authorize automated access, and provider-specific API mapping may be needed. Do not post API keys in this public repository or HTML.

## Notes

The research metrics are descriptive and can be highly unstable for small samples. This website is not a betting system and does not place wagers. Manual browser imports and tracking are local to that browser; they do not automatically synchronize across devices. GitHub Actions schedules can start later than requested.
