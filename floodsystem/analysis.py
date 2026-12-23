import matplotlib.dates as mdt
import numpy as np


def polyfit(dates, levels, p):
    """Fit a polynomial of degree p. Return it with the date offset (in days) it uses"""
    x = mdt.date2num(dates)
    p_coeff = np.polyfit(x - x[0], levels, p)
    return np.poly1d(p_coeff), x[0]
