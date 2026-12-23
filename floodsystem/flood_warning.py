import datetime
from concurrent.futures import ThreadPoolExecutor

import matplotlib.dates as mdt

from floodsystem.analysis import polyfit
from floodsystem.datafetcher import fetch_measure_levels


def flood_warning(station, days):
    """Return how fast the level is changing now (m/day), from a degree 5 fit"""
    dates, levels = fetch_measure_levels(station.measure_id, dt=datetime.timedelta(days=days))
    poly, d0 = polyfit(dates, levels, 5)
    return poly.deriv(m=1)(mdt.date2num(dates[-1]) - d0)


def consistent(stations, dt):
    """Return the stations with enough readings in the last dt days to fit a trend"""
    def enough_readings(station):
        dates, levels = fetch_measure_levels(station.measure_id, dt=datetime.timedelta(days=dt))
        return len(levels) > 5

    # A request can take 30 s, so do a few at once
    with ThreadPoolExecutor(4) as pool:
        return [s for s, enough in zip(stations, pool.map(enough_readings, stations)) if enough]


def flood_warning_rel(station, dt):
    """Return a risk level from the average level over the last dt days"""
    dates, levels = fetch_measure_levels(station.measure_id, dt=datetime.timedelta(days=dt))
    avg = sum(levels)/len(levels)

    # Compare within the typical range, because some gauges measure from sea
    # level and 90% of 50 m is not "nearly at the top"
    low, high = station.typical_range
    rel = (avg - low)/(high - low)

    if rel >= 1:
        return 'Severe risk'
    if rel >= 0.9:
        return 'High risk'
    if rel >= 0:
        return 'Moderate risk'
    return 'Low risk'
