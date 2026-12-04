# Mini projekat 4: optimizacija i skaliranje

Program računa ukupan prihod po gostu iz velikog broja rezervacija.
Iznos rezervacije je noćenja × cijena, uz 10% popusta za 7 ili više noćenja.

## Fajlovi

- `pipeline.py` - podaci i tri verzije: Python, NumPy i Dask
- `profile_slow.py` - profilisanje spore verzije (cProfile)
- `benchmark.py` - mjerenje vremena (timeit) i grafik
- `results/` - izlaz profilisanja i grafik

## Pokretanje

```bash
pip install -r requirements.txt
python profile_slow.py
python benchmark.py
```

## 1. Spora funkcija

`revenue_slow` prolazi kroz rezervacije jednu po jednu u Python petlji i za
svaku poziva funkciju `amount`.

## 2. Profilisanje

Rezultat `cProfile` za 1.000.000 rezervacija:

```text
   ncalls  tottime  cumtime  function
        1    0.139    0.208  revenue_slow
  1000000    0.069    0.069  amount
```

Usko grlo je petlja i milion poziva funkcije `amount`. Svaki red se obrađuje
posebno u Pythonu, što je sporo.

## 3. Ubrzanje (NumPy)

Petlja je zamijenjena NumPy operacijama nad cijelim nizom:

```python
amounts = nights * prices * np.where(nights >= 7, 0.9, 1.0)
np.bincount(guests, weights=amounts, minlength=1000)
```

Rezultat je isti kao kod spore verzije (provjera sa `np.allclose` u
`benchmark.py`).

| Broj redova | Python (ms) | NumPy (ms) | Ubrzanje |
|---:|---:|---:|---:|
| 10.000 | 1.29 | 0.03 | **40x** |
| 100.000 | 12.70 | 0.28 | **45x** |
| 1.000.000 | 127.38 | 4.03 | **32x** |

## 4. Skaliranje (Dask)

Isti kod radi nad `dask.array` nizovima podijeljenim na blokove od 2.000.000
redova, koji se obrađuju paralelno.

| Broj redova | NumPy (ms) | Dask (ms) | Ubrzanje |
|---:|---:|---:|---:|
| 5.000.000 | 21.54 | 18.66 | **1.2x** |
| 10.000.000 | 44.60 | 33.07 | **1.3x** |
| 20.000.000 | 102.71 | 58.72 | **1.7x** |
| 40.000.000 | 500.45 | 131.92 | **3.8x** |

![Grafik ubrzanja](results/speedup.png)

## Zaključak

NumPy je ubrzao obradu 32–45 puta, što je više od traženih 5 puta. Dask na
manjim skupovima donosi malo jer je NumPy već brz, ali sa rastom podataka
ubrzanje raste (3.8x na 40 miliona redova).

## Upotreba AI

AI (Claude) je korišćen za izbor primjera koji se optimizuje. Predložio je
obradu rezervacija iz domaćeg 1, jer ima jednostavnu petlju koja je spora na
velikom broju podataka. AI je pomogao i oko strukture projekta, koda i README-a.
Mjerenja sam pokrenuo na svom računaru.

Upotrijebljeni upiti:

1. *"Predloži jednostavan primjer iz mog domaćeg 1 (obrada rezervacija) koji
   mogu optimizovati. Napiši namjerno sporu verziju u čistom Pythonu, sa
   petljom koja obrađuje red po red."*
2. *"Na osnovu zahtjeva zadatka (profilisanje, ubrzanje NumPy-jem, skaliranje
   Dask-om, README sa tabelom i grafikom) predloži jednostavnu strukturu
   fajlova: jedan fajl sa funkcijama, jedan za profilisanje i jedan za
   mjerenje."*
3. *"Napiši README na našem jeziku sa ovim dijelovima: opis zadatka,
   pokretanje, spora funkcija, rezultat profilisanja i usko grlo, NumPy
   ubrzanje sa tabelom, Dask skaliranje sa tabelom, grafik, kratak zaključak i
   upotrijebljeni upiti. Koristi stvarne rezultate iz mojih mjerenja."*
