import dask.array as da
import numpy as np

from pipeline import amount, make_data, revenue_dask, revenue_numpy, revenue_slow


def test_discount_from_seven_nights():
    assert amount(6, 100.0) == 600.0
    assert amount(7, 100.0) == 630.0


def test_numpy_matches_python():
    g, n, p = make_data(50_000, n_guests=100)
    slow = revenue_slow(g.tolist(), n.tolist(), p.tolist(), n_guests=100)
    assert np.allclose(slow, revenue_numpy(g, n, p, n_guests=100))


def test_dask_matches_numpy():
    g, n, p = make_data(50_000, n_guests=100)
    dg, dn, dp = (da.from_array(a, chunks=10_000) for a in (g, n, p))
    assert np.allclose(revenue_numpy(g, n, p, n_guests=100), revenue_dask(dg, dn, dp, n_guests=100))
