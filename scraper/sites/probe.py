"""What each named site gives a plain HTTP fetch, before any site-specific parsing.

A site counts as readable when the fetched HTML already contains its event listings.
That is the question the plan leaves open, so the report answers it per site.
"""
from ..fetch import fetch
from ..models import SiteReport

SITES = [
    ("Visit Qatar", "https://www.visitqatar.com/intl-en/events-calendar"),
    ("ILoveQatar", "https://www.iloveqatar.net/events"),
    ("Qatar Calendar", "https://www.qatarcalendar.com/"),
    ("Qatar Foundation", "https://www.qf.org.qa/events"),
    ("Qatar University", "https://www.qu.edu.qa/events"),
]

# Markers that mean "the listings are in the HTML", one per site family.
MARKERS = {
    "Visit Qatar": "vq-event-listing__result",
    "ILoveQatar": "event",
    "Qatar Calendar": "vq-event-listing__result",
    "Qatar Foundation": "events/",
    "Qatar University": "events/",
}


def probe(site, url, timeout=30):
    status, final_url, body, elapsed, error = fetch(url, timeout=timeout)
    rep = SiteReport(site=site, url=url, requested=url, final_url=final_url,
                     status=status, bytes=len(body))
    if error:
        rep.note = error
    if site == "Visit Qatar":
        rep.events = body.count('class="vq-event-listing__result"')
    if site == "Qatar Calendar" and "visitqatar.com" in final_url:
        rep.note = "redirects to visitqatar.com/intl-en/events-calendar"
        rep.events = body.count('class="vq-event-listing__result"')
    return rep
