import dask.array as da
import numpy as np


def make_data(n):
    rng = np.random.default_rng(42)
    guests = rng.integers(0, 1000, n)
    nights = rng.integers(1, 15, n)
    prices = rng.uniform(20, 150, n)
    return guests, nights, prices


def amount(nights, price):
    if nights >= 7:
        return nights * price * 0.9
    return nights * price


def revenue_slow(guests, nights, prices):
    totals = [0.0] * 1000
    for i in range(len(guests)):
        totals[guests[i]] += amount(nights[i], prices[i])
    return totals


def revenue_numpy(guests, nights, prices):
    amounts = nights * prices * np.where(nights >= 7, 0.9, 1.0)
    return np.bincount(guests, weights=amounts, minlength=1000)


def revenue_dask(guests, nights, prices):
    amounts = nights * prices * da.where(nights >= 7, 0.9, 1.0)
    return da.bincount(guests, weights=amounts, minlength=1000).compute()
