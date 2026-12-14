# automated-scrape-events

A scraper that turns Qatar's public event calendars into records a database can hold. It fetches the Visit Qatar calendar, parses every listing on it into a record, de-duplicates, and writes both JSON and a SQLite table. It also checks the four other sites the project plan names and reports what each one gives a plain HTTP fetch.

## Demo

Also on YouTube: [qatar-events-scraper - events scraper demo](https://youtu.be/gp4wdWBM-IU).

## The result

One run of `python -m scraper.cli` on 13 December 2026, against the five sites the plan names:

- **20 event cards parsed, 10 unique events** after de-duplication. The calendar emits each event twice.
- **Every field filled for all 10 events**: title, venue with coordinates, description, start date, end date, event link, category.
- **1 of the 5 sites serves its listings in the HTML.** ILoveQatar answers 403 to a non-browser client, Qatar Calendar redirects to the Visit Qatar calendar and is the same listings, and the Qatar Foundation and Qatar University pages answer 200 with no event records in the HTML because their listings are built by JavaScript.
- The same 10 rows go into `data/events.db` with the plan's `events(id, name, date, location, description)` table, covering 14 December 2026 to 30 January 2027.
- The whole run takes about 4.3 seconds.

The numbers, the per-site table and the ten events are in [docs/results.md](docs/results.md), which `scripts/report.py` writes from the run's own `data/events.json` and `data/site_report.json`. Nothing in that file is typed by hand.

## The figure

![Events recovered per site, and field completeness](docs/figures/extraction.png)

Left: unique events recovered from one HTTP fetch per site, with the reason for each zero. Right: how many of the ten parsed events have each field filled. Drawn by `scripts/report.py` from the run's output.

## The demo

`docs/demo/events-demo.mp4` is an 8.7-second silent capture of the run, rendered from its own stdout. The same text is in `docs/demo/events-demo-transcript.txt`. Regenerate it with `python scripts/make_demo_video.py`, which runs the scraper again and records what it prints.

## Running it

```bash
python -m scraper.cli        # data/events.json, data/events.db, data/site_report.json
python scripts/report.py     # docs/results.md, docs/figures/extraction.png
python scripts/make_demo_video.py
```

The scraper itself needs nothing outside the Python standard library. The figure and the video need `matplotlib`, `Pillow` and `ffmpeg`.

## Layout

| Path | What it is |
| --- | --- |
| `scraper/fetch.py` | One HTTP GET with browser headers. No JavaScript runs, which is what the site report measures |
| `scraper/sites/visitqatar.py` | The Visit Qatar card parser: title, venue and coordinates, description, category, dates |
| `scraper/sites/probe.py` | The check of the other four sites, one fetch each |
| `scraper/cli.py` | Runs both, de-duplicates, writes the JSON, the SQLite table and the site report |
| `scraper/models.py` | The `Event` record and the field list |
| `scripts/report.py` | Builds `docs/results.md` and the figure from the run's output |
| `scripts/make_demo_video.py` | Runs the scraper and renders its stdout as the demo video |
| `notebook.ipynb` | The original plan, kept as written |

## Known limits

- The parser matches Visit Qatar's markup with regular expressions. A change to that markup breaks it, and there is no test holding the shape yet.
- One page only. The calendar's "View more" is client-side, so this covers the ten events on the first page's payload, not the whole month.
- The calendar prints a year only when it is not the current one, so the year for the other dates comes from `--year`. The listing's own text is kept in `date_text` beside the parsed dates.
- The site repeats each event twice; de-duplication is on title, venue and both dates.
- The plan calls for PostgreSQL. The run writes SQLite because that is what the machine it runs on has; the table shape is the plan's, with the extra columns the site provides.
- ILoveQatar, the Qatar Foundation and Qatar University are not scraped. One refuses a plain fetch and two need JavaScript, which is the Selenium case the plan describes. Making those three work is the next step, not something this run does.

## Author

Elsayed Elmandoh - NLP/LLM Engineer - [elsayedelmandoh.github.io](https://elsayedelmandoh.github.io/)
