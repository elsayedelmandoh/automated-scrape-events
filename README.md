# automated-scrape-events

A written plan for a tool that would pull event listings off Qatari websites (Visit Qatar, ILoveQatar, Qatar Calendar, the Qatar Foundation and Qatar University sites), extract the name, date, location and description of each event, and hold them in a database for a mobile app.

The repository is the plan. No cell in the notebook runs against a real site.

## What is in the repository

| Path | What it is |
| --- | --- |
| `notebook.ipynb` | 14 markdown cells and 14 code cells: the plan in six steps, with illustrative snippets for each |
| `README.md` | This file |

## What the plan proposes

1. **Targets:** the five sites above, each to get its own spider.
2. **Scraping:** Scrapy for the listings, Selenium where a page needs JavaScript.
3. **Storage:** a PostgreSQL `events` table holding id, name, date, location and description.
4. **Extraction:** spaCy for named entities, or a Hugging Face transformer fine-tuned for NER.
5. **API:** FastAPI serving `GET /events` from that table.
6. **Schedule:** an Apache Airflow DAG that runs the spider daily.

## What it actually did

Measured by running the notebook's own code cells, in order, in a clean Python 3.10 environment:

- **0 of the 14 code cells complete.** The first fails on `import scrapy` (`ModuleNotFoundError`); the cells after it fail on the names those imports would have defined (`webdriver`, `spacy`, `pipeline`, `FastAPI`, `DAG`, `PythonOperator`).
- The spider the notebook writes targets `https://example.com/events` and parses `div.event`, `h2`, `span.date`, `span.location` and `p.description`. That is the shape of a listing page, not a real one.
- The Airflow task body is the comment "implementation lsa htt3ml", which says the implementation is still to be written.

So there is no extraction result to report. No scraper in the repository points at a real page, so nothing has been counted, and no event has been extracted from any site.

## The plan as written

![The pipeline the notebook describes](docs/figures/plan.png)

The figure redraws the six steps the notebook sets out, from the five target sites through Scrapy and Selenium, the PostgreSQL table, the NER or transformer pass, the FastAPI endpoint and the daily Airflow run. It is the plan, not a record of a run.

## Known limits

- No scraper, no dataset, no output, and no database: nothing here executes.
- No demo video, because nothing runs.
- The five sites are named but none has been inspected, so it is not yet known whether their listings sit in the HTML, behind JavaScript, or behind an API. The choice between Scrapy and Selenium depends on that, and it has not been tested.
- The two extraction routes are alternatives, not a pipeline: the notebook shows spaCy and a transformer side by side without deciding between them.

## Author

Elsayed Elmandoh - NLP/LLM Engineer - [elsayedelmandoh.github.io](https://elsayedelmandoh.github.io/)
