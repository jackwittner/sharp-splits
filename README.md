# Sharp Splits

Every game in the NFL, college football, NBA and college basketball, checked several times a day for sides that are getting **under 50% of the bets but over 50% of the handle**. Each side is scored by its gap (handle % minus bets %):

| Tier | Gap |
|---|---|
| Strong | 20+ points |
| Solid | 10 to 19 points |
| Lean | under 10 points |

The data comes from the free DraftKings Network betting splits page. It has bets % and handle % for the spread, moneyline and total on every game. BetMGM only publishes its splits once a week for selected NFL games, so it can't power a daily tool.

## What you get

* **Live dashboard** on GitHub Pages, refreshed about every 2 hours from 9 AM to 7 PM Central. You can filter it by league, market and minimum gap, and it has a full table of every game's splits.
* **Morning email** through Resend with the top 25 sides.
* **History**: every run is saved to `data/history/`, so later you can check how the signals actually performed.

## Setup (about 10 minutes)

1. Create a new GitHub repo named `sharp-splits` and push these files to it.
2. **Settings > Pages**: set Source to "Deploy from a branch", branch `main`, folder `/docs`.
3. **Settings > Secrets and variables > Actions**: add these secrets.
   * `RESEND_API_KEY`: you can reuse your touchpoints report key
   * `EMAIL_TO`: your address (use commas to add more than one)
   * `EMAIL_FROM` (optional): a verified sender such as `Sharp Splits <splits@yourdomain.com>`
4. **Actions tab > Sharp Splits > Run workflow**, and check "Send the email" to test it.
5. Your dashboard will be at `https://<your-username>.github.io/sharp-splits/`

If the repo is public, the dashboard is public too. A private repo needs a paid GitHub plan to use Pages. On a free plan, keep the repo private and rely on the email, or make it public.

## Changing things

* **Schedule**: `.github/workflows/splits.yml`. GitHub cron runs on UTC, so in daylight saving time every run lands an hour later in Central time.
* **Date window per league**: `LEAGUES` in `splits.py`. Football defaults to the next 7 days and basketball to today.
* **Tier cutoffs**: `tier()` in `splits.py`.

## If a league comes back empty

The parser reads the page's text in order instead of depending on exact HTML tags. When a league returns zero games, the run saves the raw page as a `debug-pages` artifact on the Actions run page. Send me that file and the parser can be adjusted quickly.

## Run locally

```
pip install -r requirements.txt
python main.py                  # builds docs/index.html and data/
python tests/make_fixture.py && PYTHONPATH=. python tests/demo.py   # offline test with sample data
```
