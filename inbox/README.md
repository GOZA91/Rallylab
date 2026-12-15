# Weekly import inbox

Add an authorized completed-match CSV or JSON file here, then use **Actions → RallyLab weekly results refresh → Run workflow** or wait until Monday.

The script validates set scores and merges new records into `updates/latest.json` without overwriting existing match history. Use the root `weekly_csv_template.csv` format. Do not upload login credentials, API keys or private information.

To automate imports without manually adding files, configure repository secret `RALLYLAB_FEED_URL` with an authorized HTTPS CSV/JSON export endpoint. Without either a feed or an inbox file, scheduled checks do not add new data.
