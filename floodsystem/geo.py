# Copyright (C) 2018 Garth N. Wells
#
# SPDX-License-Identifier: MIT
"""This module contains a collection of functions related to
geographical data.

"""

from haversine import haversine

from floodsystem.utils import sorted_by_key


def stations_by_distance(stations, p):
    """Return (name, town, distance in km) for each station, nearest to p first"""
    distance = [(station.name, station.town, haversine(station.coord, p)) for station in stations]
    return sorted_by_key(distance, 2)


def stations_within_radius(stations, centre, r):
    """Return the names of stations within r km of centre"""
    return [station.name for station in stations if haversine(station.coord, centre) <= r]


def rivers_with_station(stations):
    return sorted({station.river for station in stations if station.river is not None})


def stations_by_river(stations):
    """Return a dictionary of river name to a sorted list of its station names"""
    ret = {}
    for station in stations:
        if station.river is not None:
            ret.setdefault(station.river, []).append(station.name)
    for names in ret.values():
        names.sort()
    return ret


def rivers_by_station_number(stations, N):
    """Return the N rivers with the most stations, plus any that tie with the Nth"""
    counts = [(river, len(names)) for river, names in stations_by_river(stations).items()]
    counts = sorted_by_key(counts, 1, reverse=True)
    if N < 1 or N >= len(counts):
        return counts[:max(N, 0)]
    return [river for river in counts if river[1] >= counts[N - 1][1]]
