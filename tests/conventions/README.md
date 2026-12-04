# 📏 `conventions/`

The convention tests of SimpleERP's `AGENT.md`, run against every Python file of `src/hscaffold/` and `tests/`,
and against the names of the other files there (D38).

One scanner per rule lives in `scanners/<topic>/`, each reading a repository tree and returning its breaches as
`path:line` texts. `catalog/` lists the rules, `base/` holds the shared scanner and the fixture loader, and `fixtures/`
holds one broken fixture per rule (`*.py.txt`, copied into a temporary tree as `.py`) and `clean/`, which follows every
rule. The table of rules, scanners and fixtures is at the top of [`AGENT.md`](../../AGENT.md).

Specified in [t01-engine-core](../../docs/specs/03-technical/t01-engine-core/README.md), REQ-T01-06.
