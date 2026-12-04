import cProfile

from pipeline import make_data, revenue_slow

guests, nights, prices = make_data(1_000_000)
guests, nights, prices = guests.tolist(), nights.tolist(), prices.tolist()

cProfile.run("revenue_slow(guests, nights, prices)", sort="tottime")
