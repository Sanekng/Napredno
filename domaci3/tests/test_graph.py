import pytest

from travel_planner.data import build_sample_graph
from travel_planner.graph import Graph, NoRouteError, UnknownCityError


@pytest.fixture
def graph() -> Graph:
    return build_sample_graph()


def test_fastest_route_uses_toll_road(graph: Graph) -> None:
    route = graph.shortest_route("Podgorica", "Kotor", "time")
    assert route.path == ["Podgorica", "Kotor"]
    assert route.total_time_h == 1.2
    assert route.total_cost_eur == 15


def test_cheapest_route_avoids_toll_road(graph: Graph) -> None:
    route = graph.shortest_route("Podgorica", "Kotor", "cost")
    assert route.path == ["Podgorica", "Cetinje", "Kotor"]
    assert route.total_cost_eur == 9
    assert route.total_time_h == 1.5


def test_same_start_and_end_gives_zero_route(graph: Graph) -> None:
    route = graph.shortest_route("Budva", "Budva")
    assert route.path == ["Budva"]
    assert route.total_time_h == 0
    assert route.total_cost_eur == 0


def test_unknown_city_raises(graph: Graph) -> None:
    with pytest.raises(UnknownCityError):
        graph.shortest_route("Podgorica", "Atlantis")


def test_invalid_optimize_value_raises(graph: Graph) -> None:
    with pytest.raises(ValueError, match="optimize"):
        graph.shortest_route("Podgorica", "Kotor", "comfort")


def test_disconnected_cities_raise_no_route() -> None:
    g = Graph()
    g.add_road("A", "B", 1, 1)
    g.add_road("C", "D", 1, 1)
    with pytest.raises(NoRouteError):
        g.shortest_route("A", "D")


@pytest.mark.parametrize(
    ("time_h", "cost_eur"),
    [(0, 5), (-1, 5), (1, -0.01)],
)
def test_add_road_rejects_invalid_weights(time_h: float, cost_eur: float) -> None:
    with pytest.raises(ValueError):
        Graph().add_road("A", "B", time_h, cost_eur)


def test_add_road_rejects_loop() -> None:
    with pytest.raises(ValueError):
        Graph().add_road("A", "A", 1, 1)


def test_roads_work_in_both_directions(graph: Graph) -> None:
    there = graph.shortest_route("Niksic", "Sarajevo")
    back = graph.shortest_route("Sarajevo", "Niksic")
    assert there.path == list(reversed(back.path))
    assert there.total_time_h == back.total_time_h


def test_cities_are_sorted_and_unique(graph: Graph) -> None:
    cities = graph.cities()
    assert cities == sorted(set(cities))
    assert "Podgorica" in cities
