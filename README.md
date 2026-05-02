# LegacyLab

LegacyLab is an OpenEnv environment for evaluating agents on practical legacy database tasks. It provides an isolated SQLite database, SQL actions, observations with engine feedback, and task-specific reward grading.

## Capabilities

- **Database tasks:** parse currency-formatted values, deduplicate case-insensitive inventory records, and perform schema migrations while preserving related data.
- **Agent interface:** execute SQL or submit a solution through OpenEnv's environment API.
- **Local UI and API:** inspect actions in a browser dashboard or integrate through the FastAPI service.
- **Repeatable episodes:** reset the environment to recreate its seed database and task state.

The default database is in-memory and contains synthetic sample data. It is intended for development and evaluation, not production workloads.

## Requirements

- Python 3.10 or newer
- [uv](https://docs.astral.sh/uv/) for locked dependency installation

## Install and run

```bash
git clone https://github.com/LegacyLab/LegacyLab.git
cd LegacyLab
uv sync
uv run uvicorn server.app:app --host 127.0.0.1 --port 7860
```

Open [http://127.0.0.1:7860](http://127.0.0.1:7860) to use the dashboard. The OpenEnv service exposes reset, step, state, schema, health, and WebSocket routes.

## Actions and observations

`execute_sql` accepts a SQL statement and returns selected rows or a structured error. Successful SQL actions receive a small step reward. `submit_solution` submits an answer for grading and marks the episode complete.

Observations include `success`, optional `data`, optional `error_message`, optional `feedback`, `done`, and `reward`. Task level is selected when resetting an episode: `easy`, `medium`, or `hard`.

## Tests

Install the test extra and run the suite:

```bash
uv sync --extra test
uv run pytest -q
```

The tests cover reset behavior, query results, SQL errors, grading outcomes, and invalid actions.

## Benchmark

Run the local action-path microbenchmark:

```bash
uv run python benchmarks/benchmark_environment.py --iterations 10000
```

### Recorded baseline

One local run on macOS with Python 3.10.22 and the default four-row in-memory SQLite database. It measures sequential `SELECT COUNT(*)` environment actions, excluding HTTP and network overhead.

| Iterations | Throughput | Median | p95 | p99 |
| ---: | ---: | ---: | ---: | ---: |
| 10,000 | 135,018 actions/s | 0.0073 ms | 0.0076 ms | 0.0083 ms |

Treat this as a machine-specific baseline; rerun under the same conditions when comparing changes.

## Docker

```bash
docker build -t legacylab .
docker run --rm -p 7860:7860 legacylab
```
