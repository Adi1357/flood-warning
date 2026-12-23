"""Fetch the latest river levels in England, plot them and flag stations at risk"""
import datetime
import os

from floodsystem.datafetcher import fetch_measure_levels
from floodsystem.flood import stations_highest_rel_level, stations_level_over_threshold
from floodsystem.flood_warning import consistent, flood_warning, flood_warning_rel
from floodsystem.geo import rivers_by_station_number, stations_by_distance
from floodsystem.plot import plot_station_map, plot_water_level_with_fit
from floodsystem.station import inconsistent_typical_range_stations
from floodsystem.stationdata import build_station_list, update_water_levels


def run():
    stations = build_station_list()
    update_water_levels(stations)
    known = [s for s in stations if s.relative_water_level() is not None]
    print('{} stations, {} with a current level and a usable typical range'.format(len(stations), len(known)))
    print('{} have a missing or inconsistent typical range'.format(len(inconsistent_typical_range_stations(stations))))
    print('Most stations:', ', '.join('{} ({})'.format(*r) for r in rivers_by_station_number(stations, 3)))

    os.makedirs('figures', exist_ok=True)
    now = datetime.datetime.now(datetime.timezone.utc)
    fig, _ = plot_station_map(stations, 'River levels in England, {:%d %B %Y %H:%M} UTC'.format(now))
    fig.savefig('figures/map.png', dpi=150)

    # The API is slow, so only look closely at the ten highest
    over = [station for station, _ in stations_level_over_threshold(stations, 1)]
    highest = consistent(stations_highest_rel_level(over, 10), 10)
    print('\n{} stations are above their typical range. The highest:'.format(len(over)))
    for station in highest:
        print('{:24}{:24}{:5.2f}{:+8.2f} m/day   {}'.format(
            station.name[:23], station.river[:23], station.relative_water_level(),
            flood_warning(station, 10), flood_warning_rel(station, 10)))

    severe = [s.name for s in highest if flood_warning(s, 10) > -0.02 and flood_warning_rel(s, 10) == 'Severe risk']
    print('Severe risk and not falling:', ', '.join(severe) or 'none')

    if highest:
        station = highest[0]
        dates, levels = fetch_measure_levels(station.measure_id, dt=datetime.timedelta(days=2))
        fig, _ = plot_water_level_with_fit(station, dates, levels, 4)
        fig.savefig('figures/levels.png', dpi=150)
        nearest = stations_by_distance([s for s in stations if s is not station], station.coord)[:3]
        print('\nNearest to {}: {}'.format(
            station.name, ', '.join('{} ({:.0f} km)'.format(name, km) for name, _, km in nearest)))


if __name__ == '__main__':
    run()
