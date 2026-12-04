"""Profilisanje spore verzije pomoću cProfile.

Pokretanje: python profile_slow.py
Rezultat se ispisuje i čuva u results/profile.txt.
"""

import cProfile
import io
import pstats
from pathlib import Path

from pipeline import make_data, revenue_slow

N_ROWS = 1_000_000


def main():
    guests, nights, prices = make_data(N_ROWS)
    rows = (guests.tolist(), nights.tolist(), prices.tolist())

    profiler = cProfile.Profile()
    profiler.enable()
    revenue_slow(*rows)
    profiler.disable()

    out = io.StringIO()
    pstats.Stats(profiler, stream=out).sort_stats("tottime").print_stats(8)
    report = out.getvalue()
    print(report)

    Path("results").mkdir(exist_ok=True)
    Path("results/profile.txt").write_text(report)


if __name__ == "__main__":
    main()
