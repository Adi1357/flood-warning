"""Does the polynomial trend predict the next few hours better than assuming no change?"""
import datetime
import random
from concurrent.futures import ThreadPoolExecutor

import matplotlib.dates as mdt
import numpy as np

from floodsystem.analysis import polyfit
from floodsystem.datafetcher import fetch_measure_levels
from floodsystem.stationdata import build_station_list

STATIONS, DAYS = 40, 28
HOURS = [1, 3, 6, 12]
FITS = [(4, 2), (5, 10)]  # (degree, days of history), as used in run.py


def errors(station):
    """Return absolute errors [fit or no change, hour, start time], in typical ranges"""
    dates, levels = fetch_measure_levels(station.measure_id, dt=datetime.timedelta(days=DAYS))
    if not levels:
        return []
    t, y = mdt.date2num(dates), np.array(levels)
    low, high = station.typical_range
    rows = []
    # Start every 12 hours, and only fit to readings from before the start
    for start in np.arange(t[0] + 10, t[-1] - 0.5, 0.5):
        now = np.searchsorted(t, start, side='right') - 1
        later = [np.argmin(abs(t - t[now] - h/24)) for h in HOURS]
        if any(abs(t[i] - t[now] - h/24) > 0.02 for i, h in zip(later, HOURS)):
            continue  # gap in the readings
        guesses = [np.full(len(HOURS), y[now])]
        for degree, days in FITS:
            past = (t > t[now] - days) & (t <= t[now])
            poly, d0 = polyfit(np.array(dates)[past], y[past], degree)
            guesses.append(poly(t[later] - d0))
        rows.append(abs(np.array(guesses) - y[later])/(high - low))
    return rows


def run():
    stations = [s for s in build_station_list() if s.typical_range_consistent()]
    sample = random.Random(1).sample(stations, STATIONS)

    with ThreadPoolExecutor(4) as pool:
        results = [r for r in pool.map(errors, sample) if r]

    # Average within each station first so every station counts equally
    stations = np.array([np.mean(r, axis=0) for r in results])*100
    print('{} stations, {} forecasts. Mean error, % of typical range'.format(
        len(results), sum(len(r) for r in results)))
    print('{:26}'.format('hours ahead') + ''.join('{:>7}'.format(h) for h in HOURS))
    names = ['no change'] + ['degree {}, last {} days'.format(*f) for f in FITS]
    for i, name in enumerate(names):
        print('{:26}'.format(name) + ''.join('{:7.1f}'.format(e) for e in stations[:, i].mean(axis=0)))
    for i, name in enumerate(names[1:], 1):
        wins = (stations[:, i] < stations[:, 0]).sum(axis=0)
        print('{:26}'.format('stations where fit wins') + ''.join('{:7d}'.format(n) for n in wins) + '  ' + name)


if __name__ == '__main__':
    run()
