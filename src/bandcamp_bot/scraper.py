import requests
from requests.exceptions import HTTPError
import time
import random
from bs4 import BeautifulSoup
from bandcamp_bot. logger import setup_logger, setup_failure_logger
import logging
from bandcamp_bot.config import PROJECT_ROOT
import logging.handlers
import json

class TrackParsingError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

    def __str__(self):
        return f"TRACK PARSING ERROR ON URL: {self.message}"

_MAX_RETRIES = 3
DEFAULT_HEADER = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate',
        'Referer': 'https://bandcamp.com/',
        'Connection': 'keep-alive'
    }


setup_logger()
setup_failure_logger()

logger = logging.getLogger(__name__)
failures = logging.getLogger("failures")

def _get_random_backoff() -> float:
    base = 360
    base += random.uniform(0, base * 0.25)
    return base

def get_soup(
        url: str,
        params: dict[str, str] | None = None,
        header: dict[str, str] | None = None
) -> BeautifulSoup:
    if header is None:
        header = DEFAULT_HEADER.copy()

    retries = 0
    while True:
        try:
            logger.info(f"trying url: {url}")
            r = requests.get(url, params=params, headers=header)
            r.raise_for_status()
        except HTTPError as e:
            if retries >= _MAX_RETRIES:
                logger.warning(f"REQUEST to {url} failed with too many retries. NOT RETRYING")
                failures.error(url)
                raise
            status = r.status_code
            if status in [429, 502, 503, 504]:
                sleep_num = _get_random_backoff()
                time.sleep(sleep_num)
                retries += 1
                logger.warning(f"REQUEST to {url} failed with status code {status}... retrying after {sleep_num} seconds")
            else:
                logger.warning(f"REQUEST to {url} failed with status code {status}. NOT RETRYING")
                failures.error(url)
                raise
            continue
        else:
            logger.info(f"succesfully retrieved url: {url}")
            break

    soup = BeautifulSoup(r.text, 'html.parser')
    return soup

def extract_album_metadata(soup: BeautifulSoup, orig_url: str) -> dict[str, any]:
    meta = soup.find("script", attrs={"data-tralbum":True})
    if meta is None:
        raise TrackParsingError(orig_url)
    else:
        data_tralbum_str = meta['data-tralbum']
        data_tralbum = json.loads(data_tralbum_str)
        return data_tralbum

def main():
    url = "https://panchiko.bandcamp.com/album/d-e-a-t-h-m-e-t-a-l"
    r = get_soup(url)
    with open('../../output/test.json', 'w') as f:
        json.dump(extract_album_metadata(r, url), f, indent=4)

if __name__ == '__main__':
    main()