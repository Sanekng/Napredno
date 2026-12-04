# Mini project 4: optimization and scaling

The program calculates the total revenue per guest from a large number of
reservations. A reservation amount is nights × price, with a 10% discount for
7 or more nights.

## Files

- `pipeline.py` - data generation and three versions: Python, NumPy and Dask
- `profile_slow.py` - profiling of the slow version (cProfile)
- `benchmark.py` - time measurements (timeit) and the chart
- `results/` - profiling output and the chart

## Run

```bash
pip install -r requirements.txt
python profile_slow.py
python benchmark.py
```

## 1. Slow function

`revenue_slow` goes through the reservations one by one in a Python loop and
calls `amount` for each of them.

## 2. Profiling

`cProfile` output for 1,000,000 reservations:

```text
   ncalls  tottime  cumtime  function
        1    0.138    0.206  revenue_slow
  1000000    0.068    0.068  amount
```

The bottleneck is the loop and the million calls to `amount`. Every row is
processed separately in Python, which is slow.

## 3. Speedup (NumPy)

The loop is replaced with NumPy operations on the whole array:

```python
amounts = nights * prices * np.where(nights >= 7, 0.9, 1.0)
np.bincount(guests, weights=amounts, minlength=1000)
```

The result is the same as in the slow version (checked with `np.allclose` in
`benchmark.py`).

| Rows | Python (ms) | NumPy (ms) | Speedup |
|---:|---:|---:|---:|
| 10,000 | 1.28 | 0.03 | **39x** |
| 100,000 | 12.75 | 0.28 | **46x** |
| 1,000,000 | 127.16 | 4.96 | **26x** |

## 4. Scaling (Dask)

The same code runs on `dask.array` arrays split into chunks of 2,000,000 rows,
which are processed in parallel.

| Rows | NumPy (ms) | Dask (ms) | Speedup |
|---:|---:|---:|---:|
| 5,000,000 | 22.19 | 19.13 | **1.2x** |
| 10,000,000 | 44.04 | 31.68 | **1.4x** |
| 20,000,000 | 93.21 | 59.10 | **1.6x** |
| 40,000,000 | 244.55 | 114.34 | **2.1x** |

![Speedup chart](results/speedup.png)

## Conclusion

NumPy made the processing 26–46 times faster, which is more than the required
5 times. On smaller datasets Dask does not help much because NumPy is already
fast, but the speedup grows with the data size (2.1x on 40 million rows).

## AI usage

AI (Claude) was used to pick the example to optimize. It suggested the
reservation processing from homework 1, because it has a simple loop that is
slow on a large amount of data. AI also helped with the project structure, the
code and this README. I ran the measurements on my own computer.

Prompts used:

1. *"Suggest a simple example from my homework 1 (reservation processing) that
   I can optimize. Write a deliberately slow version in pure Python, with a
   loop that processes one row at a time."*
2. *"Based on the assignment requirements (profiling, NumPy speedup, Dask
   scaling, README with a table and a chart), suggest a simple file layout: one
   file with the functions, one for profiling and one for the measurements."*
3. *"Write a README with these sections: task description, how to run, slow
   function, profiling result and bottleneck, NumPy speedup with a table, Dask
   scaling with a table, chart, short conclusion and prompts used. Use the real
   results from my measurements."*
