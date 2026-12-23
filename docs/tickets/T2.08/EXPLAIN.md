# 🎫 T2.08: Replay from `harness.yaml` with no question

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold init --config harness.yaml` replays a saved setup and asks no question, with or without a terminal.
- The file is loaded, scanned for credentials and checked against the registry before anything is written.
- The summary is printed without its confirmation question, then the generation runs.
- A refused file ends with exit code 2 and the field named. A folder already set up prints a hint and ends with 0.

## 🏗️ How it works

1. **The command passes the option on:** `init` takes `--config` and hands everything to one call, with no branch, in [`src/hscaffold/commands/init/init.py:77-78`](../../../src/hscaffold/commands/init/init.py#L77-L78).
2. **The launch chooses:** with no file it starts the wizard, otherwise the replay, in [`src/hscaffold/modules/setup/launches/launch.py:52`](../../../src/hscaffold/modules/setup/launches/launch.py#L52).
3. **The file is loaded:** it must be the folder's own `harness.yaml`, and a file error is wrapped into a replay error (exit 2), in [`src/hscaffold/modules/setup/replays/replay.py:95-116`](../../../src/hscaffold/modules/setup/replays/replay.py#L95-L116).
4. **Credentials are refused:** the dumped configuration is walked and the first value that looks like a token is named, in [`src/hscaffold/modules/setup/credential_scans/credential_scan.py:70`](../../../src/hscaffold/modules/setup/credential_scans/credential_scan.py#L70) and [`:84`](../../../src/hscaffold/modules/setup/credential_scans/credential_scan.py#L84).
5. **Names are checked:** languages and AI tools against the registry, then the toolchains against the packs, in [`src/hscaffold/modules/setup/registry_checks/registry_check.py:81`](../../../src/hscaffold/modules/setup/registry_checks/registry_check.py#L81).
6. **The folder is checked:** a finished setup prints the path and the upgrade hint and returns 0, in [`src/hscaffold/modules/setup/replays/replay.py:128-136`](../../../src/hscaffold/modules/setup/replays/replay.py#L128-L136).
7. **The summary is shown, not confirmed:** groups per pack then per AI tool, and a clash of two sources is refused, in [`src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py:62`](../../../src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py#L62) and [`:81-106`](../../../src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py#L81-L106).
8. **The generation runs:** `SetupGeneration.generate()` of T2.07 and its exit code are returned, in [`src/hscaffold/modules/setup/replays/replay.py:137-147`](../../../src/hscaffold/modules/setup/replays/replay.py#L137-L147).
9. **Errors:** one base and five subclasses, in [`src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py`](../../../src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [23-24](../../../src/hscaffold/commands/README.md#L23), [64](../../../src/hscaffold/commands/README.md#L64), [112-114](../../../src/hscaffold/commands/README.md#L112), [173-187](../../../src/hscaffold/commands/README.md#L173), [257](../../../src/hscaffold/commands/README.md#L257), [297-299](../../../src/hscaffold/commands/README.md#L297) | +25 | −12 |
| [`src/hscaffold/commands/init/init.py`](../../../src/hscaffold/commands/init/init.py) | Modified | [13](../../../src/hscaffold/commands/init/init.py#L13), [18](../../../src/hscaffold/commands/init/init.py#L18), [24](../../../src/hscaffold/commands/init/init.py#L24), [27-33](../../../src/hscaffold/commands/init/init.py#L27), [39](../../../src/hscaffold/commands/init/init.py#L39), [68](../../../src/hscaffold/commands/init/init.py#L68), [70](../../../src/hscaffold/commands/init/init.py#L70), [75](../../../src/hscaffold/commands/init/init.py#L75), [77-78](../../../src/hscaffold/commands/init/init.py#L77) | +16 | −6 |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Modified | [28-30](../../../src/hscaffold/modules/setup/README.md#L28), [65-69](../../../src/hscaffold/modules/setup/README.md#L65), [77-78](../../../src/hscaffold/modules/setup/README.md#L77), [109-115](../../../src/hscaffold/modules/setup/README.md#L109), [241-291](../../../src/hscaffold/modules/setup/README.md#L241), [454-455](../../../src/hscaffold/modules/setup/README.md#L454), [626](../../../src/hscaffold/modules/setup/README.md#L626), [652](../../../src/hscaffold/modules/setup/README.md#L652), [667-669](../../../src/hscaffold/modules/setup/README.md#L667) | +75 | −3 |
| [`src/hscaffold/modules/setup/credential_scans/__init__.py`](../../../src/hscaffold/modules/setup/credential_scans/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/credential_scans/credential_scan.py`](../../../src/hscaffold/modules/setup/credential_scans/credential_scan.py) | Added | [1-100](../../../src/hscaffold/modules/setup/credential_scans/credential_scan.py#L1) | +100 | −0 |
| [`src/hscaffold/modules/setup/launches/__init__.py`](../../../src/hscaffold/modules/setup/launches/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/launches/launch.py`](../../../src/hscaffold/modules/setup/launches/launch.py) | Added | [1-66](../../../src/hscaffold/modules/setup/launches/launch.py#L1) | +66 | −0 |
| [`src/hscaffold/modules/setup/registry_checks/__init__.py`](../../../src/hscaffold/modules/setup/registry_checks/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/registry_checks/registry_check.py`](../../../src/hscaffold/modules/setup/registry_checks/registry_check.py) | Added | [1-113](../../../src/hscaffold/modules/setup/registry_checks/registry_check.py#L1) | +113 | −0 |
| [`src/hscaffold/modules/setup/replays/__init__.py`](../../../src/hscaffold/modules/setup/replays/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/replays/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/replays/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/modules/setup/replays/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py`](../../../src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py) | Added | [1-38](../../../src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/modules/setup/replays/replay.py`](../../../src/hscaffold/modules/setup/replays/replay.py) | Added | [1-147](../../../src/hscaffold/modules/setup/replays/replay.py#L1) | +147 | −0 |
| [`src/hscaffold/modules/setup/unattended_summaries/__init__.py`](../../../src/hscaffold/modules/setup/unattended_summaries/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py`](../../../src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py) | Added | [1-106](../../../src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py#L1) | +106 | −0 |
| [`tests/conventions/scanners/shape/entity_folder.py`](../../../tests/conventions/scanners/shape/entity_folder.py) | Modified | [25](../../../tests/conventions/scanners/shape/entity_folder.py#L25) | +1 | −1 |
| [`tests/e2e/.graphify/GRAPH_REPORT.md`](../../../tests/e2e/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +30 | −23 |
| [`tests/e2e/.graphify/graph.svg`](../../../tests/e2e/.graphify/graph.svg) | Modified | 🔄 generated | +2890 | −1571 |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | Modified | [14-16](../../../tests/e2e/README.md#L14), [22-24](../../../tests/e2e/README.md#L22), [44-46](../../../tests/e2e/README.md#L44), [57-60](../../../tests/e2e/README.md#L57), [101-122](../../../tests/e2e/README.md#L101), [174-202](../../../tests/e2e/README.md#L174), [259-262](../../../tests/e2e/README.md#L259), [274](../../../tests/e2e/README.md#L274), [280-281](../../../tests/e2e/README.md#L280), [289-290](../../../tests/e2e/README.md#L289), [302-304](../../../tests/e2e/README.md#L302), [306](../../../tests/e2e/README.md#L306) | +77 | −7 |
| [`tests/e2e/replays/conftest.py`](../../../tests/e2e/replays/conftest.py) | Added | [1-100](../../../tests/e2e/replays/conftest.py#L1) | +100 | −0 |
| [`tests/e2e/replays/test_replay_outcomes.py`](../../../tests/e2e/replays/test_replay_outcomes.py) | Added | [1-66](../../../tests/e2e/replays/test_replay_outcomes.py#L1) | +66 | −0 |
| [`tests/e2e/replays/test_replay_refusals.py`](../../../tests/e2e/replays/test_replay_refusals.py) | Added | [1-111](../../../tests/e2e/replays/test_replay_refusals.py#L1) | +111 | −0 |
| [`tests/setup/commands/test_init_config.py`](../../../tests/setup/commands/test_init_config.py) | Added | [1-95](../../../tests/setup/commands/test_init_config.py#L1) | +95 | −0 |
| [`tests/setup/credential_scans/test_credential_scan.py`](../../../tests/setup/credential_scans/test_credential_scan.py) | Added | [1-91](../../../tests/setup/credential_scans/test_credential_scan.py#L1) | +91 | −0 |
| [`tests/setup/launches/stdin_watch.py`](../../../tests/setup/launches/stdin_watch.py) | Added | [1-18](../../../tests/setup/launches/stdin_watch.py#L1) | +18 | −0 |
| [`tests/setup/launches/test_launch.py`](../../../tests/setup/launches/test_launch.py) | Added | [1-84](../../../tests/setup/launches/test_launch.py#L1) | +84 | −0 |
| [`tests/setup/registry_checks/stand_in_scanner.py`](../../../tests/setup/registry_checks/stand_in_scanner.py) | Added | [1-18](../../../tests/setup/registry_checks/stand_in_scanner.py#L1) | +18 | −0 |
| [`tests/setup/registry_checks/test_registry_check.py`](../../../tests/setup/registry_checks/test_registry_check.py) | Added | [1-79](../../../tests/setup/registry_checks/test_registry_check.py#L1) | +79 | −0 |
| [`tests/setup/replays/conftest.py`](../../../tests/setup/replays/conftest.py) | Added | [1-76](../../../tests/setup/replays/conftest.py#L1) | +76 | −0 |
| [`tests/setup/replays/exceptions/test_replay_errors.py`](../../../tests/setup/replays/exceptions/test_replay_errors.py) | Added | [1-68](../../../tests/setup/replays/exceptions/test_replay_errors.py#L1) | +68 | −0 |
| [`tests/setup/replays/test_replay.py`](../../../tests/setup/replays/test_replay.py) | Added | [1-214](../../../tests/setup/replays/test_replay.py#L1) | +214 | −0 |
| [`tests/setup/unattended_summaries/clashing_summary.py`](../../../tests/setup/unattended_summaries/clashing_summary.py) | Added | [1-20](../../../tests/setup/unattended_summaries/clashing_summary.py#L1) | +20 | −0 |
| [`tests/setup/unattended_summaries/test_unattended_summary.py`](../../../tests/setup/unattended_summaries/test_unattended_summary.py) | Added | [1-98](../../../tests/setup/unattended_summaries/test_unattended_summary.py#L1) | +98 | −0 |
| **33 files** | | | **+4841** | **−1623** |
<!-- /changes -->

- [`src/hscaffold/commands/init/init.py`](../../../src/hscaffold/commands/init/init.py), lines [`68-78`](../../../src/hscaffold/commands/init/init.py#L68-L78): the `--config` option and the call to `SetupLaunch`.
- [`src/hscaffold/modules/setup/launches/launch.py`](../../../src/hscaffold/modules/setup/launches/launch.py): new, the wizard or replay branch lives in the module.
- [`src/hscaffold/modules/setup/replays/replay.py`](../../../src/hscaffold/modules/setup/replays/replay.py) and its [`exceptions`](../../../src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py): new, the replay order and its errors.
- [`src/hscaffold/modules/setup/credential_scans/credential_scan.py`](../../../src/hscaffold/modules/setup/credential_scans/credential_scan.py), [`registry_checks/registry_check.py`](../../../src/hscaffold/modules/setup/registry_checks/registry_check.py) and [`unattended_summaries/unattended_summary.py`](../../../src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py): new, the three checks of the replay.
- [`tests/conventions/scanners/shape/entity_folder.py`](../../../tests/conventions/scanners/shape/entity_folder.py), line [`25-26`](../../../tests/conventions/scanners/shape/entity_folder.py#L25-L26): `ches` is now singularised so that `launches/` is a valid entity folder.
- Unit tests: [`tests/setup/replays/test_replay.py`](../../../tests/setup/replays/test_replay.py), [`tests/setup/launches/test_launch.py`](../../../tests/setup/launches/test_launch.py), [`tests/setup/credential_scans/test_credential_scan.py`](../../../tests/setup/credential_scans/test_credential_scan.py), [`tests/setup/registry_checks/test_registry_check.py`](../../../tests/setup/registry_checks/test_registry_check.py), [`tests/setup/unattended_summaries/test_unattended_summary.py`](../../../tests/setup/unattended_summaries/test_unattended_summary.py), [`tests/setup/commands/test_init_config.py`](../../../tests/setup/commands/test_init_config.py) and [`tests/setup/replays/exceptions/test_replay_errors.py`](../../../tests/setup/replays/exceptions/test_replay_errors.py), with their helpers [`stdin_watch.py`](../../../tests/setup/launches/stdin_watch.py), [`stand_in_scanner.py`](../../../tests/setup/registry_checks/stand_in_scanner.py), [`clashing_summary.py`](../../../tests/setup/unattended_summaries/clashing_summary.py) and [`conftest.py`](../../../tests/setup/replays/conftest.py).
- End-to-end tests: [`tests/e2e/replays/test_replay_outcomes.py`](../../../tests/e2e/replays/test_replay_outcomes.py), [`tests/e2e/replays/test_replay_refusals.py`](../../../tests/e2e/replays/test_replay_refusals.py) and [`tests/e2e/replays/conftest.py`](../../../tests/e2e/replays/conftest.py).
- Documentation: [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) (section "The replay from harness.yaml", from line [`241`](../../../src/hscaffold/modules/setup/README.md#L241)), [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md), [`tests/e2e/README.md`](../../../tests/e2e/README.md) (replay sections, lines [`101`](../../../tests/e2e/README.md#L101) and [`174`](../../../tests/e2e/README.md#L174)) and the regenerated graphs of [`tests/e2e/.graphify/GRAPH_REPORT.md`](../../../tests/e2e/.graphify/GRAPH_REPORT.md).

## 🧪 How to test it

```bash
uv run pytest tests/setup tests/e2e/replays -n 2
uv run pytest tests/conventions -n 2
uv run mypy src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 6650 passed, 13 skipped.
- [mypy](tests-evidences/mypy.txt): no issues.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt), [onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/conventions/scanners/shape/entity_folder.py`](../../../tests/conventions/scanners/shape/entity_folder.py) | The `ches` rule turns `caches` into `cach` and is untested. Limit it or record the limit, and add a scanner test (owner K14). |
| [`src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py`](../../../src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py) | Line [76](../../../src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py#L76): `strict=False` silently drops an AI tool when fewer adapters come back. Use `strict=True` or log a WARNING (owner K12). |
| [`tests/e2e/replays/test_replay_refusals.py`](../../../tests/e2e/replays/test_replay_refusals.py) and [`tests/e2e/replays/conftest.py`](../../../tests/e2e/replays/conftest.py) | Move `TOKEN` and the `with_*` functions into the class or a `helpers.py`, as `tests/e2e/generations` does (owner K08). |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Record in the status note that a `--config` path outside the project folder is refused (exit 2), the conservative reading of the "(Proposed)" copy flow of UC-F1-08 (owner K16). |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | In step 1 and its flowchart, write "a missing, unreadable or unparsable file" instead of "an unreadable file" (owner K16). |
