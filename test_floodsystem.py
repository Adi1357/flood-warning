"""Offline tests: anything that would call the API is given made-up readings"""
import datetime

import pytest

from floodsystem import datafetcher, flood_warning, stationdata
from floodsystem.flood import stations_highest_rel_level, stations_level_over_threshold
from floodsystem.geo import (rivers_by_station_number, rivers_with_station, stations_by_distance,
                             stations_by_river, stations_within_radius)
from floodsystem.station import MonitoringStation, inconsistent_typical_range_stations

NOW = datetime.datetime.now(datetime.timezone.utc)


def make_station(name, coord=(1.0, 2.0), typical_range=(0.0, 2.0), river='River 1', level=None):
    station = MonitoringStation(name, 'measure ' + name, name, coord, typical_range, river, 'Town ' + name)
    station.latest_level = level
    return station


a = make_station('a', (1.0, 2.0), level=0.0)
b = make_station('b', (2.0, 3.0), level=3.0)
c = make_station('c', (3.0, 4.0), river='River 2', level=1.0)
d = make_station('d', (4.0, 5.0), river=None, typical_range=None, level=9.0)
stations = [a, b, c, d]


def test_geo():
    assert [s[0] for s in stations_by_distance(stations, (5, 5))] == ['d', 'c', 'b', 'a']
    # One degree is about 111 km near the equator
    assert stations_within_radius(stations, (0, 1), 240) == ['a']
    assert rivers_with_station(stations) == ['River 1', 'River 2']
    assert stations_by_river(stations) == {'River 1': ['a', 'b'], 'River 2': ['c']}


def test_rivers_by_station_number_keeps_ties():
    tied = stations + [make_station('e', river='River 3')]
    assert rivers_by_station_number(tied, 1) == [('River 1', 2)]
    assert len(rivers_by_station_number(tied, 2)) == 3
    assert len(rivers_by_station_number(tied, 10)) == 3


def test_relative_level():
    assert a.relative_water_level() == 0  # a level of exactly zero is a real reading
    assert b.relative_water_level() == 1.5
    assert d.relative_water_level() is None
    assert inconsistent_typical_range_stations(stations) == ['d']
    assert stations_level_over_threshold(stations, 1) == [(b, 1.5)]
    assert stations_highest_rel_level(stations, 2) == [b, c]


def test_fetch_measure_levels(monkeypatch):
    # The API sends the newest first, and some values are lists or missing
    items = [{'dateTime': '2026-01-01T01:00:00Z', 'value': 2.0},
             {'dateTime': '2026-01-01T00:45:00Z', 'value': [1.0, 1.5]},
             {'dateTime': '2026-01-01T00:30:00Z'},
             {'dateTime': '2026-01-01T00:15:00Z', 'value': 1.0}]
    monkeypatch.setattr(datafetcher, 'fetch', lambda url: {'items': items})
    dates, levels = datafetcher.fetch_measure_levels('offline test', datetime.timedelta(days=1))
    assert levels == [1.0, 2.0]
    assert dates[0] < dates[1]


def test_old_readings_are_ignored(monkeypatch):
    def reading(name, age):
        time = (NOW - datetime.timedelta(days=age)).isoformat()
        return {'latestReading': {'measure': 'measure ' + name, 'value': 1.0, 'dateTime': time}}
    monkeypatch.setattr(stationdata.datafetcher, 'fetch_latest_water_level_data',
                        lambda: {'items': [reading('new', 0), reading('old', 30), {}]})
    new, old = make_station('new'), make_station('old')
    stationdata.update_water_levels([new, old])
    assert new.latest_level == 1.0
    assert old.latest_level is None


def use_levels(monkeypatch, levels):
    dates = [NOW + datetime.timedelta(hours=i) for i in range(len(levels))]
    monkeypatch.setattr(flood_warning, 'fetch_measure_levels', lambda measure_id, dt: (dates, levels))


def test_flood_warning_uses_the_latest_slope(monkeypatch):
    # Falls for a day, then rises for a day, ending at +4 m/day
    use_levels(monkeypatch, [((i - 24)/24)**2*2 for i in range(49)])
    assert flood_warning.flood_warning(a, 2) == pytest.approx(4, abs=0.01)


def test_flood_warning_rel_uses_the_average(monkeypatch):
    high_up = make_station('high up', typical_range=(50.0, 52.0))
    for level, risk in [(49, 'Low risk'), (51, 'Moderate risk'), (51.9, 'High risk'), (52.5, 'Severe risk')]:
        use_levels(monkeypatch, [level]*10)
        assert flood_warning.flood_warning_rel(high_up, 1) == risk


def test_consistent_lists_each_station_once(monkeypatch):
    use_levels(monkeypatch, [1.0]*10)
    assert flood_warning.consistent([a, b], 1) == [a, b]
    use_levels(monkeypatch, [])
    assert flood_warning.consistent([a, b], 1) == []
