"""FastAPI app with two endpoints: GET /cities and POST /route."""

from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from travel_planner.data import build_sample_graph
from travel_planner.graph import NoRouteError, UnknownCityError

app = FastAPI(title="Travel Planner")
graph = build_sample_graph()


class RouteRequest(BaseModel):
    start: str = Field(min_length=1, max_length=50)
    end: str = Field(min_length=1, max_length=50)
    optimize: Literal["time", "cost"] = "time"


class RouteResponse(BaseModel):
    path: list[str]
    total_time_h: float
    total_cost_eur: float


@app.get("/cities")
def list_cities() -> list[str]:
    return graph.cities()


@app.post("/route", response_model=RouteResponse)
def plan_route(request: RouteRequest) -> RouteResponse:
    try:
        route = graph.shortest_route(request.start, request.end, request.optimize)
    except UnknownCityError as error:
        raise HTTPException(status_code=404, detail=f"Unknown city: {error}") from error
    except NoRouteError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return RouteResponse(
        path=route.path,
        total_time_h=route.total_time_h,
        total_cost_eur=route.total_cost_eur,
    )
