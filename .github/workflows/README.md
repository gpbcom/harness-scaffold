# ⚙️ `workflows/`

The CI on Windows, macOS and Linux, and the release pipeline.

Specified in [t10-distribution](../../docs/specs/03-technical/t10-distribution/README.md). Filled from T0.03 of the [roadmap](../../docs/specs/00-vision/roadmap/README.md) on.

| Workflow | Runs | Jobs |
|---|---|---|
| [`ci.yml`](ci.yml) | Every pull request, and every push to `develop` and `master` | `ruff check`, `ruff format --check`, `mypy` and `pytest` on Windows, macOS and Linux with Python 3.11, and on Linux with Python 3.14 |
