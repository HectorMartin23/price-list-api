# Price List API

A small, production-style **FastAPI** service that validates supplier price
lists and compares them against a previous version. It flags price increases
at or above a configurable threshold (5% by default), reports new and
discontinued SKUs, and returns row-level errors instead of silently fixing or
inventing data.

> **En español:** API en FastAPI que valida listas de precios y las compara con
> una versión anterior, marcando subidas del 5% o más, productos nuevos,
> descatalogados y errores por fila.

Built by **Héctor Martín Hernández**, a fourth-year Double Degree student in
Computer Engineering and Mathematics at Universidad Autónoma de Madrid (UAM),
focused on process automation, Python backend development and applied AI.

## Why this project

Distributors receive price lists from manufacturers and must load them into
their ERP without errors. A single wrong price, a duplicated SKU or an
unnoticed 8% increase becomes a real business problem. This API is the
validation and comparison layer of that workflow: deterministic, testable and
honest about doubtful data.

## Architecture

```text
app/
  main.py            Application entry point and router registration
  models.py          Pydantic request/response models
  routers/
    health.py        GET /health
    price_lists.py   POST /price-lists/validate and /compare
  services/
    validation.py    Row validation rules
    comparison.py    Version comparison and change detection
tests/
  test_api.py        API tests with fictional data
examples/            Fictional JSON and CSV price lists
```

Responsibilities are separated on purpose: routers handle HTTP, services hold
the business rules, and models define the contract. Each module is small and
cohesive so the rules can be tested without the web layer.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Service status |
| `POST` | `/price-lists/validate` | Validate rows, report errors per row |
| `POST` | `/price-lists/compare` | Compare two versions, flag increases |
| `GET` | `/docs` | Interactive OpenAPI documentation |

### Validation rules

- SKU is required and must be unique within the list.
- Price must be present and greater than zero.
- Currency must be one of `EUR`, `USD`, `GBP` (default `EUR`).
- Invalid rows are reported with their row number; nothing is corrected or
  invented on the client's behalf.

### Comparison rules

- Percentage change is computed per SKU present in both versions.
- Increases at or above `threshold_percent` (default `5`) are flagged.
- SKUs only in the current version are `new_skus`.
- SKUs only in the previous version are `discontinued_skus`.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Then open <http://localhost:8000/docs>.

## Run with Docker

```bash
docker compose up --build
```

## Examples

Validate a price list:

```bash
curl -X POST http://localhost:8000/price-lists/validate \
  -H "Content-Type: application/json" \
  -d '{"rows": [{"sku": "VALVE-100", "price": 45.90, "currency": "EUR"}, {"sku": "", "price": 5}]}'
```

Compare two versions:

```bash
curl -X POST http://localhost:8000/price-lists/compare \
  -H "Content-Type: application/json" \
  -d '{
    "threshold_percent": 5,
    "previous": [{"sku": "VALVE-100", "price": 42.50}],
    "current": [{"sku": "VALVE-100", "price": 45.90}]
  }'
```

The valve example is an 8% increase, so it appears in `flagged_increases`.

Fictional sample files live in `examples/`.

## Tests

```bash
pytest
```

## Design decisions

- **Row-level errors over whole-request rejection:** one bad row should not
  hide the state of the remaining rows.
- **Deterministic rules only:** prices are never guessed; doubtful input is
  reported for human review.
- **Small modules:** HTTP, models and business rules evolve independently.
- **No database yet:** the service is stateless by design; persistence belongs
  to the caller's ERP or storage layer.

## Limitations

- Input is JSON over HTTP; CSV files are provided as examples but are not
  parsed by an endpoint yet.
- No authentication, rate limiting or persistence in this version.
- Currency conversion is out of scope; amounts are compared as given.

## License

MIT. See `LICENSE`.
