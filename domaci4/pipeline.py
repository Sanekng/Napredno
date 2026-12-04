"""Prihod po gostu iz velikog broja rezervacija (nastavak domaćeg 1).

Svaka rezervacija ima gosta, broj noćenja i cijenu po noćenju.
Iznos = noćenja * cijena, uz 10% popusta za 7 ili više noćenja.
Rezultat je ukupan prihod za svakog gosta.

Ista obrada je napisana tri puta:
- revenue_slow  - čisti Python, petlja red po red (polazna, spora verzija)
- revenue_numpy - NumPy, vektorizovano (ubrzana verzija)
- revenue_dask  - Dask, ista NumPy logika podijeljena na blokove (skaliranje)
"""

import dask.array as da
import numpy as np

DISCOUNT_NIGHTS = 7
DISCOUNT = 0.9


def make_data(n_rows, n_guests=1000, seed=42):
    """Nasumične rezervacije: (gost, noćenja, cijena) kao NumPy nizovi."""
    rng = np.random.default_rng(seed)
    guests = rng.integers(0, n_guests, n_rows)
    nights = rng.integers(1, 15, n_rows)
    prices = rng.uniform(20.0, 150.0, n_rows).round(2)
    return guests, nights, prices


# ---------- 1. Spora verzija: čisti Python ----------

def discount_factor(nights):
    return DISCOUNT if nights >= DISCOUNT_NIGHTS else 1.0


def amount(nights, price):
    return nights * price * discount_factor(nights)


def revenue_slow(guests, nights, prices, n_guests=1000):
    totals = [0.0] * n_guests
    for g, n, p in zip(guests, nights, prices):
        totals[g] += amount(n, p)
    return totals


# ---------- 2. Brza verzija: NumPy ----------

def revenue_numpy(guests, nights, prices, n_guests=1000):
    factor = np.where(nights >= DISCOUNT_NIGHTS, DISCOUNT, 1.0)
    amounts = nights * prices * factor
    return np.bincount(guests, weights=amounts, minlength=n_guests)


# ---------- 3. Skaliranje: Dask ----------

def revenue_dask(guests, nights, prices, n_guests=1000):
    """Prima Dask nizove; svaki blok se obrađuje paralelno."""
    factor = da.where(nights >= DISCOUNT_NIGHTS, DISCOUNT, 1.0)
    amounts = nights * prices * factor
    return da.bincount(guests, weights=amounts, minlength=n_guests).compute()
