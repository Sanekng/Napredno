"""Sample road network (illustrative values, not real timetables)."""

from travel_planner.graph import Graph

# (city A, city B, time in hours, cost in EUR)
ROADS: list[tuple[str, str, float, float]] = [
    ("Podgorica", "Cetinje", 0.6, 4),
    ("Podgorica", "Niksic", 1.0, 6),
    ("Podgorica", "Bar", 0.8, 5),
    ("Podgorica", "Zabljak", 1.7, 9),
    ("Podgorica", "Kotor", 1.2, 15),  # fast toll road
    ("Cetinje", "Budva", 0.5, 3),
    ("Cetinje", "Kotor", 0.9, 5),
    ("Budva", "Kotor", 0.5, 3),
    ("Budva", "Bar", 0.5, 3),
    ("Niksic", "Zabljak", 1.2, 7),
    ("Niksic", "Sarajevo", 3.5, 20),
    ("Kotor", "Dubrovnik", 1.5, 12),
]


def build_sample_graph() -> Graph:
    graph = Graph()
    for a, b, time_h, cost_eur in ROADS:
        graph.add_road(a, b, time_h, cost_eur)
    return graph
