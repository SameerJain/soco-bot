# SoCo Bot

Posts one news story about society and computing to Discord every 2 days. It runs free on GitHub Actions.

It belongs to the Society and Computing Club at the University at Buffalo. Every story it posts also shows up on [the club's website](https://ubsoco.com/news.html):

![The Tech News page, led by a story SoCo Bot posted](docs/news.jpg)

## How it picks a story
1. If the club added a story to its website, that one goes first.
2. Otherwise it reads the news feeds listed in `settings.py` and keeps stories from the last week that are about both technology and society. Outlets that only cover that anyway skip the check.
3. It scores each one by outlet, topic and age. Outlets it used in its last two posts score lower.
4. The top 25 get a boost if people are discussing them on Hacker News or other outlets are covering them too.
5. It never posts the same story twice, even from a different outlet.

## Setup
Go to *Actions → SoCo Bot → Run workflow* and pick a mode:
   - `dry-run`: show the top picks without posting
   - `force`: post now
   - `due`: post only if 2 days have passed

After that, it runs once a day by itself. It's set for 10 am Eastern, but GitHub often starts it hours later. Automatic runs show up as "Scheduled" in the Actions tab. Open a run to see whether it posted or said `Not due yet`.

## Adding a story yourself
Add it to `news.json` in [the website's repo](https://github.com/SameerJain/soco-website). The bot posts it on its next turn, ahead of the feeds, as long as it's from the last 30 days and hasn't been posted. The website and the club's Google Site show it right away.

Every story the bot posts is saved in `posted.json` on the `bot-state` branch, with its picture and the text shown under the headline. Both sites read that file, so don't rename it or the branch.

## Deadline reminders for the e-board
Once a day the bot also checks when each event's room, food permit, flyer and SEAS bulletin email are due. It posts in the e-board's channel 3 days before and again on the day.

- To turn it on, make a webhook in that channel and save it as a repository secret named `BOARD_WEBHOOK_URL`. Without it, nothing is posted.
- Event dates are in `EVENTS` in `settings.py`. Change a date and its deadlines move with it.
- `python board_reminders.py --dry-run` prints every deadline still to come. Running the workflow by hand prints them too, and never posts them.

## Changing things
- Outlets, keywords, and how often it posts: `settings.py`
- Time of day: the `cron` line in `.github/workflows/soco.yml` (UTC)

## Testing
`python -m unittest`

## Contributing
Just do the standard branch and PR for whatever it is you desire!
