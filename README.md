# SoCo Bot

Posts one news story about society and computing to Discord every 2 days. It runs free on GitHub Actions.

## Setup
Go to *Actions → SoCo Bot → Run workflow* and pick a mode:
   - `dry-run`: show the top picks without posting
   - `force`: post now
   - `due`: post only if 2 days have passed

After that, it runs every morning by itself. Automatic runs show up as "Scheduled" in the Actions tab. Open a run to see whether it posted or said `Not due yet`.

## Adding a story yourself
Add it to `news.json` in [the website's repo](https://github.com/SameerJain/soco-website). The bot posts it on its next turn, ahead of the feeds, as long as it's from the last 30 days and hasn't been posted. The website and the club's Google Site show it right away.

Every story the bot posts is saved in `posted.json` on the `bot-state` branch, with its picture and the text shown under the headline. Both sites read that file, so don't rename it or the branch.

## Changing things
- Outlets, keywords, and how often it posts: `settings.py`
- Time of day: the `cron` line in `.github/workflows/soco.yml` (UTC)

## Testing
`python -m unittest`

## Contributing
Just do the standard branch and PR for whatever it is you desire!
