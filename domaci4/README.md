# Mini projekat 4: optimizacija i skaliranje

Nastavak domaćeg 1 (obrada rezervacija). Za veliki broj rezervacija računa se
ukupan prihod po gostu: iznos = noćenja × cijena, uz 10% popusta za 7 ili više
noćenja. Ista obrada je napisana u čistom Pythonu, u NumPy-ju i u Dask-u, a
testovi provjeravaju da sve tri verzije daju isti rezultat.

## Struktura

- `pipeline.py` - podaci (`make_data`) i tri verzije obrade:
  `revenue_slow` (Python), `revenue_numpy` (NumPy), `revenue_dask` (Dask).
- `profile_slow.py` - profilisanje spore verzije pomoću `cProfile`.
- `benchmark.py` - mjerenje pomoću `timeit`, pravi tabelu i grafik.
- `tests/test_pipeline.py` - provjera da sve verzije daju isti rezultat.
- `results/` - `profile.txt`, `results.md` i `speedup.png`.

## Pokretanje

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python profile_slow.py
python benchmark.py
```

## 1. Spora funkcija

`revenue_slow` prolazi kroz rezervacije red po red u Python petlji i za svaki
red poziva `amount()`, a ona poziva `discount_factor()`:

```python
for g, n, p in zip(guests, nights, prices):
    totals[g] += amount(n, p)
```

## 2. Profilisanje (cProfile, 1.000.000 redova)

```text
   ncalls  tottime  cumtime  function
        1    0.123    0.269  revenue_slow
  1000000    0.099    0.146  amount
  1000000    0.047    0.047  discount_factor
```

Usko grlo je petlja: 2 miliona poziva Python funkcija, po dva za svaki red.
Sam račun je jednostavan, a vrijeme odlazi na interpreter: poziv funkcije,
pakovanje brojeva u Python objekte i indeksiranje liste za svaki red posebno.
Cijeli izvještaj je u `results/profile.txt`.

## 3. Ubrzanje pomoću NumPy-ja

Petlja je zamijenjena operacijama nad cijelim nizom odjednom:

```python
factor = np.where(nights >= 7, 0.9, 1.0)
amounts = nights * prices * factor
totals = np.bincount(guests, weights=amounts, minlength=n_guests)
```

`np.where` zamjenjuje `if` za popust, a `np.bincount` sabira iznose po gostu
(isto što i `totals[g] += ...`). Rezultat je isti (`np.allclose`). To se
provjerava u testovima i prije svakog mjerenja.

## 4. Skaliranje pomoću Dask-a

Ista NumPy logika radi nad `dask.array` nizovima podijeljenim na blokove od
2.000.000 redova. Dask obrađuje blokove paralelno na više jezgara, a na kraju
sabira djelimične rezultate `bincount`-a. Mjereno na skupovima od 5 do 40
miliona redova (MacBook, 8 jezgara, 8 GB RAM).

## 5. Rezultati

Najbolje vrijeme od 3 mjerenja (`timeit.repeat`). Rezultati se malo razlikuju
od pokretanja do pokretanja.

### Python vs NumPy

| Broj redova | Python (ms) | NumPy (ms) | Ubrzanje |
|---:|---:|---:|---:|
| 10,000 | 1.49 | 0.03 | **47x** |
| 100,000 | 14.77 | 0.28 | **53x** |
| 1,000,000 | 147.74 | 3.98 | **37x** |

### NumPy vs Dask

| Broj redova | NumPy (ms) | Dask (ms) | Ubrzanje |
|---:|---:|---:|---:|
| 5,000,000 | 21.37 | 19.05 | **1.1x** |
| 10,000,000 | 41.50 | 30.84 | **1.3x** |
| 20,000,000 | 91.00 | 59.13 | **1.5x** |
| 40,000,000 | 237.28 | 118.87 | **2.0x** |

![Grafik ubrzanja](results/speedup.png)

## Zaključak

- Profilisanje je pokazalo da vrijeme ne troši račun nego Python petlja i
  milioni poziva malih funkcija.
- NumPy daje **37–53x** ubrzanje uz isti rezultat, što je mnogo više od
  traženih 5x.
- Dask daje dodatno ubrzanje tek na većim skupovima (**2x** na 40 miliona
  redova). Na manjim skupovima NumPy je već jako brz, pa trošak raspoređivanja
  blokova pojede većinu dobitka. Dask ima smisla kada podataka ima mnogo, a
  može da radi i sa skupovima koji ne staju u memoriju.

## Upotreba AI alata

Kod i izvještaj su napravljeni uz pomoć Claude Code (Anthropic). Upotrijebljeni
upit:

> Complete another domaci4 in the folder. Use simple code that successfully
> completes the task without overcomplicating.

Uz upit je poslata slika postavke zadatka (Mini projekat 4: optimizacija i
skaliranje). AI je izabrao obradu rezervacija iz domaćeg 1, napisao kod,
pokrenuo profilisanje i mjerenja i napisao ovaj izvještaj. Sve rezultate u
tabelama proizvela su mjerenja na mom računaru (`python benchmark.py`), a
ispravnost provjeravaju testovi (`pytest`).
