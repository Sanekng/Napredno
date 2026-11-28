# Travel Planner

A small FastAPI service that finds the fastest or cheapest route between cities.
Cities and roads form a weighted graph, and the route is found with Dijkstra's
algorithm. This is the first building block of a larger Travel Planner project.

## Endpoints

| Method | Path      | Description                                        |
|--------|-----------|----------------------------------------------------|
| GET    | `/cities` | List of all known cities                           |
| POST   | `/route`  | Best route between two cities (`time` or `cost`)   |

Example:

```bash
curl -X POST http://127.0.0.1:8000/route \
  -H "Content-Type: application/json" \
  -d '{"start": "Podgorica", "end": "Kotor", "optimize": "cost"}'
```

```json
{"path": ["Podgorica", "Cetinje", "Kotor"], "total_time_h": 1.5, "total_cost_eur": 9.0}
```

Errors: `404` for an unknown city or no route, `422` for invalid input.

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn travel_planner.main:app --reload
```

Interactive docs: http://127.0.0.1:8000/docs

## Checks

```bash
ruff check .
mypy travel_planner tests
pytest --cov=travel_planner
bandit -r travel_planner -c pyproject.toml
pip-audit -r requirements.txt
```

The same steps run in GitHub Actions (`.github/workflows/ci.yml`) on every push
and pull request.

## Tests

`tests/test_graph.py` tests the routing logic (fastest vs cheapest route, same
start and end, unknown city, disconnected cities, invalid weights, invalid
`optimize` value, symmetry of roads). `tests/test_api.py` tests the HTTP layer
(success, 404, 422 for a wrong `optimize` value and for an empty city name).

## Security scan results

<!-- Fill in after running the commands above on your machine. -->

- **bandit:** _paste the summary here (e.g. "No issues identified")._
- **pip-audit:** _paste the summary here. If a vulnerability is reported, either
  upgrade the package in `requirements.txt` or explain why it does not affect
  this project._

## Risks and mitigations

1. **Invalid or malicious input.** A client could send empty, huge or wrongly
   typed fields. *Mitigation:* Pydantic validates every request (length limits
   on city names, `optimize` restricted to `"time"` or `"cost"`); invalid
   requests get `422`. The graph also rejects negative or zero weights.
2. **Vulnerable dependencies (supply chain).** A library we depend on may have a
   known vulnerability. *Mitigation:* `pip-audit` runs in CI on every push,
   dependencies are listed with version ranges in `requirements.txt` and are
   updated when the audit reports a problem.
3. **Information leakage through errors.** Stack traces or internal details in
   responses help attackers. *Mitigation:* the API returns only short, fixed
   error messages through `HTTPException`; the app is not run in debug mode;
   no secrets are stored in the code or repository.
4. **Denial of service by many requests.** Repeated route requests could
   overload the server. *Mitigation:* the graph is small and Dijkstra is fast;
   in production a rate limit would be set on the reverse proxy (e.g. nginx).
   Not implemented in this small project.
5. **Unsafe code patterns.** *Mitigation:* the code uses no `eval`, `exec`,
   `pickle`, shell commands or SQL; `bandit` checks this automatically.
