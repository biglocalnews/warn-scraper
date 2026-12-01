import datetime
import logging
from pathlib import Path

from pyquery import PyQuery as pq

from .. import utils

__authors__ = ["Ash1R", "stucka"]
__tags__ = ["html", "pdf"]
__source__ = {
    "name": "Workforce Development Hawaii",
    "url": "https://labor.hawaii.gov/wdc/real-time-warn-updates/",
}

logger = logging.getLogger(__name__)


def scrape(
    data_dir: Path = utils.WARN_DATA_DIR,
    cache_dir: Path = utils.WARN_CACHE_DIR,
) -> Path:
    """
    Scrape data from Hawaii.

    Keyword arguments:
    data_dir -- the Path were the result will be saved (default WARN_DATA_DIR)
    cache_dir -- the Path where results can be cached (default WARN_CACHE_DIR)
    Returns: the Path where the file is written
    """
    firstpageurl = "https://labor.hawaii.gov/wdd/warn-notices/"

    firstpage = utils.get_url(firstpageurl)
    container = pq(firstpage.text)("div#container_main")[0]

    masterlist = []
    headers = ["Company", "Date", "PDF url", "location", "jobs"]

    for item in pq(container)("li"):
        line: dict = {}

        for headeritem in headers:
            line[headeritem] = None

        linktext = pq(item)("a").text()

        linkurl = pq(item)("a").attr("href")

        line["location"] = linkurl

        datetext = linktext.split("–")[-1].strip()
        line["Date"] = datetext

        try:
            parsed_date = datetime.datetime.strptime(datetext, "%B %d, %Y").strftime(
                "%Y-%m-%d"
            )
            line["Date"] = parsed_date
        except ValueError:
            logger.debug(f"Date error: '{datetext}',  leaving intact")

        company = "–".join(linktext.split("–")[:-1]).strip()
        line["Company"] = company

        masterlist.append(line)

    output_csv = data_dir / "hi.csv"
    utils.write_dict_rows_to_csv(output_csv, headers, masterlist)
    return output_csv


if __name__ == "__main__":
    scrape()
