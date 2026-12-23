from floodsystem.utils import sorted_by_key


def stations_level_over_threshold(stations, tol):
    """Return (station, relative level) for stations with a relative level over tol"""
    level_over_threshold_list = []
    for station in stations:
        level = station.relative_water_level()
        if level is not None and level > tol:
            level_over_threshold_list.append((station, level))
    return level_over_threshold_list


def stations_highest_rel_level(stations, N):
    """Return the N stations with the highest relative level, highest first"""
    relative_levels = [(station, station.relative_water_level()) for station in stations
                       if station.relative_water_level() is not None]
    return [station for station, _ in sorted_by_key(relative_levels, 1, reverse=True)[:N]]
