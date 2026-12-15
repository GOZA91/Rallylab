# Weekly import inbox

Place a licensed/permitted completed-match CSV or JSON file in this folder. The [RallyLab site and weekly data](../.github/workflows/weekly-data.yml) GitHub Action checks this folder on Mondays or when manually run.

Use the repository's `weekly_csv_template.csv` format. The updater verifies the set scores, removes exact duplicates, and preserves existing match records. A compatible feed URL configured as a repository secret can make the weekly imports automatic.

Never commit API keys or private credentials into this public repository.
