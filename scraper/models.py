"""The record the scraper produces, and the fields it can fill."""
from dataclasses import dataclass, asdict, field

FIELDS = ("title", "venue", "description", "date_text", "start_date", "end_date", "url", "category", "lat", "lon")


@dataclass
class Event:
    title: str = ""
    venue: str = ""
    description: str = ""
    date_text: str = ""
    start_date: str = ""          # ISO date when the listing gives a day and a month
    end_date: str = ""
    url: str = ""
    category: str = ""
    lat: float | None = None
    lon: float | None = None

    def as_dict(self):
        return asdict(self)


@dataclass
class SiteReport:
    """What one site returned to a plain HTTP fetch, and how much of it was usable."""
    site: str
    url: str
    requested: str
    final_url: str = ""
    status: int = 0
    bytes: int = 0
    note: str = ""
    events: int = 0
    fields: dict = field(default_factory=dict)
