# Copyright (C) 2018 Garth N. Wells
#
# SPDX-License-Identifier: MIT
"""This module provides functionality for retrieving real-time and
latest time history level data

"""

import datetime
import json
import os
from functools import lru_cache

import dateutil.parser
import requests


def fetch(url):
    """Fetch data from url and return fetched JSON object"""
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    return r.json()


def dump(data, filename):
    """Save JSON object to file"""
    with open(filename, 'w') as f:
        json.dump(data, f)


def load(filename):
    """Load JSON object from file"""
    with open(filename, 'r') as f:
        return json.load(f)


def fetch_station_data(use_cache=True):
    """Fetch data from Environment agency for all active river level
    monitoring stations via a REST API and return retrieved data as a
    JSON object.

    Fetched data is dumped to a cache file so on subsequent call it can
    optionally be retrieved from the cache file. This is faster than
    retrieval over the Internet and avoids excessive calls to the
    Environment Agency service.

    """

    # URL for retrieving data for active stations with river level
    # monitoring (see
    # http://environment.data.gov.uk/flood-monitoring/doc/reference)
    url = "https://environment.data.gov.uk/flood-monitoring/id/stations?status=Active&parameter=level&qualifier=Stage&_view=full"  # noqa

    sub_dir = 'cache'
    os.makedirs(sub_dir, exist_ok=True)
    cache_file = os.path.join(sub_dir, 'station_data.json')

    # Attempt to load station data from file, otherwise fetch over
    # Internet
    if use_cache:
        try:
            # Attempt to load from file
            data = load(cache_file)
        except FileNotFoundError:
            # If load from file fails, fetch and dump to file
            data = fetch(url)
            dump(data, cache_file)
    else:
        # Fetch and dump to file
        data = fetch(url)
        dump(data, cache_file)

    return data


def fetch_latest_water_level_data(use_cache=False):
    """Fetch latest levels from all 'measures'. Returns JSON object"""

    # URL for retrieving data
    url = "https://environment.data.gov.uk/flood-monitoring/id/measures?parameter=level&qualifier=Stage&qualifier=level"  # noqa

    sub_dir = 'cache'
    os.makedirs(sub_dir, exist_ok=True)
    cache_file = os.path.join(sub_dir, 'level_data.json')

    # Attempt to load level data from file, otherwise fetch over
    # Internet
    if use_cache:
        try:
            # Attempt to load from file
            data = load(cache_file)
        except FileNotFoundError:
            data = fetch(url)
            dump(data, cache_file)
    else:
        data = fetch(url)
        dump(data, cache_file)

    return data


# Cached so the plot and the risk checks share one download per station
@lru_cache(maxsize=None)
def fetch_measure_levels(measure_id, dt):
    """Fetch measure levels from latest reading and going back a period
    dt. Return list of dates and a list of values, oldest first.

    """

    # Current time (UTC)
    now = datetime.datetime.now(datetime.timezone.utc)

    # Start time for data
    start = now - dt

    # Construct URL for fetching data
    url_base = measure_id
    url_options = "/readings/?_sorted&since=" + start.strftime('%Y-%m-%dT%H:%M:%SZ')
    url = url_base + url_options

    # Fetch data
    data = fetch(url)

    # Extract dates and levels
    dates, levels = [], []
    # The API returns the newest reading first
    for measure in reversed(data['items']):
        # Skip readings that are missing, or a list of conflicting values
        if isinstance(measure.get('value'), (int, float)):
            dates.append(dateutil.parser.parse(measure['dateTime']))
            levels.append(measure['value'])

    return dates, levels
