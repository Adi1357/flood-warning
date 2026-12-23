import math

import matplotlib.dates as mdt
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from floodsystem.analysis import polyfit

BLUE, ORANGE, GREY, INK = '#257de0', '#f47230', '#666666', '#191919'


def plot_water_levels(station, dates, levels):
    """Plot recent levels at a station against its typical range"""
    fig, ax = plt.subplots(figsize=(9, 4.5))
    low, high = station.typical_range

    ax.axhspan(low, high, color='#efefef', zorder=0)
    ax.text(0.01, high, 'typical high', color=GREY, va='bottom', transform=ax.get_yaxis_transform())
    ax.text(0.01, low, 'typical low', color=GREY, va='bottom', transform=ax.get_yaxis_transform())
    ax.plot(dates, levels, color=BLUE, lw=2, label='water level')

    ax.set_ylabel('water level (m)')
    ax.set_title('{}, {}'.format(station.name, station.river), loc='left', color=INK, weight='bold')
    ax.xaxis.set_major_formatter(mdt.ConciseDateFormatter(ax.xaxis.get_major_locator()))
    ax.spines[['top', 'right']].set_visible(False)
    ax.margins(x=0)
    return fig, ax


def plot_water_level_with_fit(station, dates, levels, p):
    fig, ax = plot_water_levels(station, dates, levels)
    poly, d0 = polyfit(dates, levels, p)
    ax.plot(dates, poly(mdt.date2num(dates) - d0), color=ORANGE, lw=2, ls='--',
            label='polynomial fit (degree {})'.format(p))
    ax.legend(frameon=False, loc='upper left', bbox_to_anchor=(0, -0.1), ncol=2)
    fig.tight_layout()
    return fig, ax


def plot_station_map(stations, title):
    """Plot every station, coloured by its level relative to its typical range"""
    known = [s for s in stations if s.relative_water_level() is not None]
    known.sort(key=lambda s: s.relative_water_level())
    over = [s for s in known if s.relative_water_level() > 1]

    fig, ax = plt.subplots(figsize=(8, 8.5))
    blues = LinearSegmentedColormap.from_list('levels', ['#cce3fd', '#338ced', '#0e3d7e'])
    points = ax.scatter([s.coord[1] for s in known], [s.coord[0] for s in known],
                        c=[s.relative_water_level() for s in known], cmap=blues, vmin=0, vmax=1, s=13, lw=0)
    ax.scatter([s.coord[1] for s in over], [s.coord[0] for s in over],
               color=ORANGE, edgecolor='white', s=80, label='above typical range ({})'.format(len(over)))

    ax.set_aspect(1/math.cos(math.radians(53)))
    ax.axis('off')
    ax.set_title(title, loc='left', color=INK, weight='bold')
    ax.legend(frameon=False, loc='upper left')
    bar = fig.colorbar(points, ax=ax, shrink=0.35, pad=0.01, ticks=[0, 1])
    bar.ax.set_yticklabels(['typical low', 'typical high'])
    bar.outline.set_visible(False)
    fig.tight_layout()
    return fig, ax
