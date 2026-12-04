import timeit

import dask.array as da
import matplotlib.pyplot as plt
import numpy as np

from pipeline import make_data, revenue_dask, revenue_numpy, revenue_slow

print("Python vs NumPy")
sizes1 = [10_000, 100_000, 1_000_000]
speedups1 = []
for n in sizes1:
    g, ni, p = make_data(n)
    gl, nl, pl = g.tolist(), ni.tolist(), p.tolist()
    assert np.allclose(revenue_slow(gl, nl, pl), revenue_numpy(g, ni, p))

    t_py = min(timeit.repeat(lambda: revenue_slow(gl, nl, pl), number=1, repeat=3))
    t_np = min(timeit.repeat(lambda: revenue_numpy(g, ni, p), number=1, repeat=3))
    speedups1.append(t_py / t_np)
    print(f"{n:>10}  python {t_py * 1000:.2f} ms  numpy {t_np * 1000:.2f} ms  {t_py / t_np:.0f}x")

print("NumPy vs Dask")
sizes2 = [5_000_000, 10_000_000, 20_000_000, 40_000_000]
times_np = []
times_dask = []
for n in sizes2:
    g, ni, p = make_data(n)
    dg = da.from_array(g, chunks=2_000_000)
    dni = da.from_array(ni, chunks=2_000_000)
    dp = da.from_array(p, chunks=2_000_000)
    assert np.allclose(revenue_numpy(g, ni, p), revenue_dask(dg, dni, dp))

    t_np = min(timeit.repeat(lambda: revenue_numpy(g, ni, p), number=1, repeat=3))
    t_dask = min(timeit.repeat(lambda: revenue_dask(dg, dni, dp), number=1, repeat=3))
    times_np.append(t_np)
    times_dask.append(t_dask)
    print(f"{n:>10}  numpy {t_np * 1000:.2f} ms  dask {t_dask * 1000:.2f} ms  {t_np / t_dask:.1f}x")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
ax1.bar([str(n) for n in sizes1], speedups1)
ax1.axhline(5, color="red", linestyle="--", label="cilj 5x")
ax1.set_title("NumPy u odnosu na Python")
ax1.set_xlabel("Broj redova")
ax1.set_ylabel("Ubrzanje (puta)")
ax1.legend()

ax2.plot([n / 1e6 for n in sizes2], times_np, "o-", label="NumPy")
ax2.plot([n / 1e6 for n in sizes2], times_dask, "o-", label="Dask")
ax2.set_title("NumPy vs Dask")
ax2.set_xlabel("Broj redova (miliona)")
ax2.set_ylabel("Vrijeme (s)")
ax2.legend()

plt.tight_layout()
plt.savefig("results/speedup.png")
