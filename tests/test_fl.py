"""Tests for the Florida scraper's handling of refused requests."""

import datetime

import niquests
import pytest

from warn.cache import Cache
from warn.scrapers import fl


class FakeSession:
    """Serve a canned first results page and refuse everything after it."""

    def __init__(self, first_page=None):
        """Set up an optional successful first response."""
        self.first_page = first_page
        self.requested = []

    def get(self, url):
        """Return a 200 for the canned page, otherwise a 403."""
        self.requested.append(url)
        response = niquests.Response()
        response.url = url
        response.status_code = 403
        if self.first_page and len(self.requested) == 1:
            response.status_code = 200
            response._content = self.first_page.encode()
        return response


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    """Skip the backoff sleeps and stop a retry loop that never ends."""
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) > 100:
            raise RuntimeError("Still retrying after 100 attempts")

    monkeypatch.setattr("tenacity.nap.time.sleep", sleep)


def _records_url():
    """Build the address of this year's results, which is never read from cache."""
    year = datetime.date.today().year
    return f"https://reactwarn.floridajobs.org/WarnList/Records?year={year}"


def test_html_gives_up_on_403(cache_dir):
    """A refused results page raises after eight tries."""
    session = FakeSession()
    with pytest.raises(niquests.HTTPError):
        fl._scrape_html(Cache(cache_dir), _records_url(), session)
    assert len(session.requested) == 8


def test_html_gives_up_on_403_from_later_page(cache_dir):
    """Retries do not multiply when a later page is refused."""
    year = datetime.date.today().year
    first_page = (
        "<table><tfoot><tr><td>"
        f'<a href="/WarnList/Records?year={year}&page=2">2</a>'
        "</td></tr></tfoot></table>"
    )
    session = FakeSession(first_page)
    with pytest.raises(niquests.HTTPError):
        fl._scrape_html(Cache(cache_dir), _records_url(), session)
    # Page 1 once, then eight tries at page 2
    assert len(session.requested) == 9


def test_pdf_gives_up_on_403(cache_dir):
    """A refused PDF raises after eight tries."""
    url = "https://reactwarn.floridajobs.org/WarnList/viewPreviousYearsPDF?year=2015"
    session = FakeSession()
    with pytest.raises(niquests.HTTPError):
        fl._scrape_pdf(Cache(cache_dir), cache_dir, url, session)
    assert len(session.requested) == 8
