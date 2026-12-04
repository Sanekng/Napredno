"""Mjerenje brzine: Python vs NumPy, pa NumPy vs Dask na većim skupovima.

Pokretanje: python benchmark.py
Pravi results/results.md (tabele) i results/speedup.png (grafik).
"""

import timeit
from pathlib import Path

import dask.array as da
import matplotlib.pyplot as plt
import numpy as np

from pipeline import make_data, revenue_dask, revenue_numpy, revenue_slow

SMALL_SIZES = [10_000, 100_000, 1_000_000]  # Python vs NumPy
LARGE_SIZES = [5_000_000, 10_000_000, 20_000_000, 40_000_000]  # NumPy vs Dask
CHUNK = 2_000_000
REPEAT = 3


def best_time(func):
    """Najbolje od REPEAT mjerenja (timeit), u sekundama."""
    return min(timeit.repeat(func, number=1, repeat=REPEAT))


def python_vs_numpy():
    rows = []
    for n in SMALL_SIZES:
        g, ni, p = make_data(n)
        lists = (g.tolist(), ni.tolist(), p.tolist())

        assert np.allclose(revenue_slow(*lists), revenue_numpy(g, ni, p))

        t_slow = best_time(lambda: revenue_slow(*lists))
        t_fast = best_time(lambda: revenue_numpy(g, ni, p))
        rows.append((n, t_slow, t_fast, t_slow / t_fast))
        print(f"{n:>11,}  python {t_slow:.4f}s  numpy {t_fast:.4f}s  x{t_slow / t_fast:.1f}")
    return rows


def numpy_vs_dask():
    rows = []
    for n in LARGE_SIZES:
        g, ni, p = make_data(n)
        dg, dni, dp = (da.from_array(a, chunks=CHUNK) for a in (g, ni, p))

        assert np.allclose(revenue_numpy(g, ni, p), revenue_dask(dg, dni, dp))

        t_np = best_time(lambda: revenue_numpy(g, ni, p))
        t_dask = best_time(lambda: revenue_dask(dg, dni, dp))
        rows.append((n, t_np, t_dask, t_np / t_dask))
        print(f"{n:>11,}  numpy {t_np:.4f}s  dask {t_dask:.4f}s  x{t_np / t_dask:.1f}")
        del g, ni, p, dg, dni, dp
    return rows


def write_table(path, small, large):
    lines = [
        "### Python vs NumPy",
        "",
        "| Broj redova | Python (ms) | NumPy (ms) | Ubrzanje |",
        "|---:|---:|---:|---:|",
    ]
    lines += [f"| {n:,} | {a * 1000:.2f} | {b * 1000:.2f} | **{s:.0f}x** |" for n, a, b, s in small]
    lines += [
        "",
        "### NumPy vs Dask",
        "",
        "| Broj redova | NumPy (ms) | Dask (ms) | Ubrzanje |",
        "|---:|---:|---:|---:|",
    ]
    lines += [f"| {n:,} | {a * 1000:.2f} | {b * 1000:.2f} | **{s:.1f}x** |" for n, a, b, s in large]
    path.write_text("\n".join(lines) + "\n")


def plot(path, small, large):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))

    labels = [f"{n:,}" for n, *_ in small]
    ax1.bar(labels, [s for *_, s in small], color="#4C72B0")
    ax1.set_title("NumPy u odnosu na čisti Python")
    ax1.set_xlabel("Broj redova")
    ax1.set_ylabel("Ubrzanje (puta)")
    ax1.axhline(5, color="red", linestyle="--", label="cilj: 5x")
    ax1.legend()

    sizes = [n / 1e6 for n, *_ in large]
    ax2.plot(sizes, [a for _, a, _, _ in large], "o-", label="NumPy (1 jezgro)")
    ax2.plot(sizes, [b for _, _, b, _ in large], "o-", label="Dask (više jezgara)")
    ax2.set_title("NumPy vs Dask na većim skupovima")
    ax2.set_xlabel("Broj redova (miliona)")
    ax2.set_ylabel("Vrijeme (s)")
    ax2.legend()

    fig.tight_layout()
    fig.savefig(path, dpi=120)


def main():
    out = Path("results")
    out.mkdir(exist_ok=True)
    print("Python vs NumPy")
    small = python_vs_numpy()
    print("NumPy vs Dask")
    large = numpy_vs_dask()
    write_table(out / "results.md", small, large)
    plot(out / "speedup.png", small, large)
    print("Sačuvano u results/")


if __name__ == "__main__":
    main()
