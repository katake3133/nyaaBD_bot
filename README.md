# nyaaBD_bot

A Telegram bot that watches the [nyaa.si](https://nyaa.si/) RSS feed and notifies you only about new BD / Blu-ray releases. It runs for free on GitHub Actions, so no server or always-on device is needed.

## Features

- **Blu-ray only**: matches any title containing `bd` in any form (`BD`, `ripbd`, `mvbd`, `remuxbd`, `BDRip`, `BDMV`, `BD-Remux`), as well as `BluRay`, `Blu-ray`, `Blu Ray`, `BRRip`, `BR-Rip`, and `REMUX`. Case-insensitive.
- **All categories**: anime, movies, series, and everything else on nyaa.si.
- **Wide coverage**: checks the first 3 RSS pages (about 225 releases) on every run.
- **No duplicates**: remembers what it has already seen in `seen.json`.
- **Informative messages**: each notification includes the title, file size, seeders, and a link to the release page.
- **Quiet first run**: sends one "bot is running" message and does not flood you with old releases.
- **Gap alert**: warns you if the site was so busy that releases may have been missed between two checks.
- **Resilient**: handles Telegram rate limits, splits long messages, skips failed pages, and never marks a release as sent unless it was actually delivered.
- **Free and serverless**: scheduled every 5 minutes with GitHub Actions.

## How it works

1. GitHub Actions runs `botnyaa.py` every 5 minutes.
2. The script fetches the nyaa.si RSS pages and filters the titles.
3. New matching releases are sent to your Telegram chat.
4. The list of seen releases is committed back to the repository.

## Disclaimer

The bot only sends links and does not download anything. Content on nyaa.si is uploaded by anonymous users and may be copyrighted or unsafe. Use at your own responsibility.
