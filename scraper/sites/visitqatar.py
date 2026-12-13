"""Visit Qatar's events calendar.

The listing is server-rendered: each event is one <div class="vq-event-listing__result">
holding a title, a venue with map coordinates, a description, category badges and a
date block. A date carries a day and a three-letter month; the year is printed only when
it differs from the current one, so a missing year is filled from --year and recorded
as derived.
"""
import html
import re

from ..models import Event

CARD_SPLIT = 'class="vq-event-listing__result"'

TITLE = re.compile(r'<h4 class="vq-card-title[^"]*">\s*<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', re.S)
VENUE = re.compile(r'<a class="vq-event-card__location[^"]*"[^>]*href="([^"]*)"[^>]*>(.*?)</a>', re.S)
DESC = re.compile(r'<div class="vq-card-text[^"]*">(.*?)</div>', re.S)
TAG = re.compile(r'<div class="badge[^"]*">(.*?)</div>', re.S)
DATE_BLOCK = re.compile(r'<div class="vq-event-dates[^"]*"[^>]*>(.*?)</div>\s*</div>', re.S)
DATE = re.compile(r'<span class="day">(\d{1,2})</span>\s*<span class="year">([A-Za-z]{3})(?:\s+(\d{4}))?</span>', re.S)
COORDS = re.compile(r"destination=(-?\d+\.\d+),(-?\d+\.\d+)")

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], start=1)}


def _text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", " ", fragment)).strip()


def _iso(day, month_abbr, listed_year, default_year):
    month = MONTHS.get(month_abbr.strip().lower()[:3])
    if not month:
        return ""
    year = int(listed_year) if listed_year else default_year
    return f"{year:04d}-{month:02d}-{int(day):02d}"


def parse(html_text, year):
    cards = html_text.split(CARD_SPLIT)[1:]
    events = []
    for card in cards:
        ev = Event()
        m = TITLE.search(card)
        if m:
            ev.url = html.unescape(m.group(1))
            ev.title = _text(m.group(2))
        m = VENUE.search(card)
        if m:
            ev.venue = _text(m.group(2))
            c = COORDS.search(html.unescape(m.group(1)))
            if c:
                ev.lat, ev.lon = float(c.group(1)), float(c.group(2))
        m = DESC.search(card)
        if m:
            ev.description = _text(m.group(1))
        m = TAG.search(card)
        if m:
            ev.category = _text(m.group(1))
        block = DATE_BLOCK.search(card)
        if block:
            dates = DATE.findall(block.group(1))
            if dates:
                ev.date_text = " to ".join(
                    f"{d} {mon}" + (f" {y}" if y else "") for d, mon, y in dates)
                ev.start_date = _iso(dates[0][0], dates[0][1], dates[0][2], year)
                ev.end_date = _iso(dates[-1][0], dates[-1][1], dates[-1][2], year)
        if ev.title:
            events.append(ev)
    return events
