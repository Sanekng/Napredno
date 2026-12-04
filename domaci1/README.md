# Reservation processing

The program loads reservations from a CSV file, calculates the amount of each
reservation (number of nights * price per night) and saves a text report.

## Project structure

- `main.py` - starts the program.
- `reservation_app/` - Python package with the application code:
  - `models.py` - the `Reservation` class.
  - `sources.py` - CSV source, memory source and the `ReservationSource` protocol.
  - `reports.py` - `TextReportWriter` and the `ReportWriter` protocol.
  - `service.py` - `ReservationService`, which coordinates the processing.
- `data/reservations.csv` - example input data.
- `output/` - directory for the generated report.
- `tests/test_service.py` - pytest tests.

A CSV row has the form `name,nights,price_per_night`, for example:

```text
Ana,2,25.00
Marko,3,10.00
```

## SRP, DIP and Protocol

Each class has one main responsibility: the source loads the data, the service
calculates the amounts and the report writer saves them. This is the Single
Responsibility Principle (SRP).

`ReservationService` receives the source and the report writer through its
constructor. It does not create concrete objects itself and depends on simple
protocols, which applies the Dependency Inversion Principle (DIP). Because of
this, a new source can be added without changing the service.

`ReservationSource` describes an object that has a `load()` method, and
`ReportWriter` describes an object that has a `write()` method. Python
`Protocol` lets concrete classes follow this contract without inheritance.

## Run

Install pytest if needed:

```text
pip install -r requirements.txt
```

Run the program with a CSV file:

```text
python main.py reservations.csv
```

The program writes `output/report.txt`. If no path is given, it uses
`data/reservations.csv`. Default paths are relative to the project directory,
so the program can also be run from another directory.

To run it with the example:

```text
python main.py
```

## Tests

```text
pytest
```

The tests use `MemoryReservationSource`, so no real CSV file is needed for
testing. The same `ReservationService` works with both the CSV and the memory
source.

The tests can also be run directly:

```text
python tests/test_service.py
```

## AI usage

AI was used as help with refactoring the code and writing the tests.

The original code was split into smaller classes. Protocol interfaces were
added, along with tests that use an alternative data source.

I reviewed the generated code and made changes to keep it simpler and easier to
understand.
