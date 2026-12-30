# 🎫 T9.27: The other runnables: telemetry, the QA proxy probe and the packaging commands

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Telemetry still delivers queued events in one background daemon thread that the command never waits for, but the thread now belongs to one runnable built by its factory.
- The QA doctor still checks what the egress proxy lets through, but the `CONNECT` is now sent by an asynchronous runnable that the doctor only runs.
- The two packaging checks no longer call `subprocess.run`: the marketplace check runs a tool's validator as the engine's fixed command, and the tool environment reads its registry listing through a new runnable that keeps standard output and standard error apart.
- For a project that sets nothing, the commands behave as before.

## 🏗️ How it works

### Telemetry

1. **Name the command:** `record_command` keeps the name and, when a delivery is pending and the command is not the one of telemetry, calls the delivery start, in [`src/hscaffold/module/telemetry/telemetry.py:350`](../../../src/hscaffold/module/telemetry/telemetry.py#L350).
2. **Build and run the worker:** the factory builds a worker for the events queued before the command began, `execute()` runs it, and the worker and its thread are kept on `Telemetry`, in [`src/hscaffold/module/telemetry/telemetry.py:233-238`](../../../src/hscaffold/module/telemetry/telemetry.py#L233-L238).
3. **Initialise:** the daemon thread is built but not started, in [`src/hscaffold/module/telemetry/worker/worker.py:78-80`](../../../src/hscaffold/module/telemetry/worker/worker.py#L78-L80).
4. **Run:** the thread is started and `run()` returns at once. A thread that cannot start leaves the events queued, in [`src/hscaffold/module/telemetry/worker/worker.py:82-96`](../../../src/hscaffold/module/telemetry/worker/worker.py#L82-L96).
5. **Deliver in the thread:** the thread builds the unchanged delivery runnable and runs it with `asyncio.run`. Any `Exception` is logged by its type name only, in [`src/hscaffold/module/telemetry/worker/worker.py:68-72`](../../../src/hscaffold/module/telemetry/worker/worker.py#L68-L72).
6. **Close:** nothing is released and the thread is never joined, in [`src/hscaffold/module/telemetry/worker/worker.py:98-100`](../../../src/hscaffold/module/telemetry/worker/worker.py#L98-L100).

### QA doctor probe

1. **Build and execute:** `_probe` asks the factory for a probe of one destination, executes it and returns its status, in [`src/hscaffold/module/qa/runner/doctor/doctor.py:192-195`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L192-L195).
2. **Initialise:** the status is reset to 0, in [`src/hscaffold/module/qa/runner/doctor/probe/probe.py:88-91`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L88-L91).
3. **Run:** one timeout covers connect, write and read. A timeout or an `OSError` logs a warning and leaves the status at 0, in [`src/hscaffold/module/qa/runner/doctor/probe/probe.py:99-104`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L99-L104).
4. **Exchange:** the probe opens the connection, sends the `CONNECT` and reads the status line, in [`src/hscaffold/module/qa/runner/doctor/probe/probe.py:75-82`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L75-L82).
5. **Close:** the stream is closed when one is open, in [`src/hscaffold/module/qa/runner/doctor/probe/probe.py:106-112`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L106-L112).

### Marketplace check

1. **Find the validator:** with no validator on the path, there is no own check, in [`packaging/marketplaces/check.py:435-439`](../../../packaging/marketplaces/check.py#L435-L439).
2. **Run it as a fixed command:** the factory builds it in the working folder, and `asyncio.wait_for` bounds it by `TIMEOUT_S`, in [`packaging/marketplaces/check.py:440-442`](../../../packaging/marketplaces/check.py#L440-L442).
3. **Decide:** a program that cannot start, a timeout or a non-zero exit code fails the check, in [`packaging/marketplaces/check.py:443-451`](../../../packaging/marketplaces/check.py#L443-L451). On a timeout, the cancellation reaches `close()`, which kills the program, in [`src/hscaffold/engine/orchestrator/run/command/command.py:135`](../../../src/hscaffold/engine/orchestrator/run/command/command.py#L135).

### Tool environment listing

1. **Build and bound:** the factory builds the listing from the environment's interpreter and the listing script, and `asyncio.wait_for` bounds it, in [`packaging/pypi/environment.py:82-87`](../../../packaging/pypi/environment.py#L82-L87).
2. **Run:** the child is started without a shell, with two separate pipes, and its outputs and exit code are kept, in [`src/hscaffold/core/packaging/listing/listing.py:67-84`](../../../src/hscaffold/core/packaging/listing/listing.py#L67-L84).
3. **Close:** a child that is still running is killed and waited for, in [`src/hscaffold/core/packaging/listing/listing.py:86-97`](../../../src/hscaffold/core/packaging/listing/listing.py#L86-L97).
4. **Judge:** a non-zero code raises `CalledProcessError` as before. Otherwise only standard output is read as JSON, in [`packaging/pypi/environment.py:88-96`](../../../packaging/pypi/environment.py#L88-L96).

```mermaid
flowchart LR
    TEL["Telemetry"] --> TW["TelemetryWorker"] --> DEL["TelemetryDelivery, in a daemon thread"]
    DOC["QaDoctor"] --> PP["ProxyProbe"] --> PROXY["Egress proxy"]
    CHK["PluginCheck"] --> FC["FixedCommand"] --> VAL["Tool validator"]
    ENV["ToolEnvironment"] --> RL["RegistryListing"] --> SCR["Listing script"]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [154-158](../../../packaging/README.md#L154), [377](../../../packaging/README.md#L377) | +6 | −2 |
| [`packaging/marketplaces/README.md`](../../../packaging/marketplaces/README.md) | Modified | [131-135](../../../packaging/marketplaces/README.md#L131) | +5 | −1 |
| [`packaging/marketplaces/check.py`](../../../packaging/marketplaces/check.py) | Modified | [4](../../../packaging/marketplaces/check.py#L4), [21-22](../../../packaging/marketplaces/check.py#L21), [60](../../../packaging/marketplaces/check.py#L60), [426](../../../packaging/marketplaces/check.py#L426), [430-433](../../../packaging/marketplaces/check.py#L430), [440](../../../packaging/marketplaces/check.py#L440), [442-443](../../../packaging/marketplaces/check.py#L442), [446-448](../../../packaging/marketplaces/check.py#L446), [removed after 10](../../../packaging/marketplaces/check.py#L10) | +15 | −14 |
| [`packaging/pypi/environment.py`](../../../packaging/pypi/environment.py) | Modified | [4](../../../packaging/pypi/environment.py#L4), [14](../../../packaging/pypi/environment.py#L14), [33-34](../../../packaging/pypi/environment.py#L33), [79-80](../../../packaging/pypi/environment.py#L79), [82](../../../packaging/pypi/environment.py#L82), [84-86](../../../packaging/pypi/environment.py#L84), [88-93](../../../packaging/pypi/environment.py#L88) | +16 | −12 |
| [`src/hscaffold/core/README.md`](../../../src/hscaffold/core/README.md) | Modified | [43](../../../src/hscaffold/core/README.md#L43), [155](../../../src/hscaffold/core/README.md#L155) | +2 | −0 |
| [`src/hscaffold/core/packaging/README.md`](../../../src/hscaffold/core/packaging/README.md) | Added | [1-131](../../../src/hscaffold/core/packaging/README.md#L1) | +131 | −0 |
| [`src/hscaffold/core/packaging/__init__.py`](../../../src/hscaffold/core/packaging/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/packaging/listing/__init__.py`](../../../src/hscaffold/core/packaging/listing/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/packaging/listing/factory/__init__.py`](../../../src/hscaffold/core/packaging/listing/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/core/packaging/listing/factory/factory.py`](../../../src/hscaffold/core/packaging/listing/factory/factory.py) | Added | [1-46](../../../src/hscaffold/core/packaging/listing/factory/factory.py#L1) | +46 | −0 |
| [`src/hscaffold/core/packaging/listing/listing.py`](../../../src/hscaffold/core/packaging/listing/listing.py) | Added | [1-97](../../../src/hscaffold/core/packaging/listing/listing.py#L1) | +97 | −0 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [210-213](../../../src/hscaffold/module/qa/README.md#L210), [822](../../../src/hscaffold/module/qa/README.md#L822) | +5 | −1 |
| [`src/hscaffold/module/qa/runner/doctor/doctor.py`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py) | Modified | [19](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L19), [53](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L53), [190](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L190), [192-195](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L192), [removed after 3](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L3), [removed after 180](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L180) | +7 | −32 |
| [`src/hscaffold/module/qa/runner/doctor/probe/__init__.py`](../../../src/hscaffold/module/qa/runner/doctor/probe/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/doctor/probe/factory/__init__.py`](../../../src/hscaffold/module/qa/runner/doctor/probe/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py`](../../../src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py) | Added | [1-62](../../../src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py#L1) | +62 | −0 |
| [`src/hscaffold/module/qa/runner/doctor/probe/probe.py`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py) | Added | [1-112](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L1) | +112 | −0 |
| [`src/hscaffold/module/telemetry/README.md`](../../../src/hscaffold/module/telemetry/README.md) | Modified | [49](../../../src/hscaffold/module/telemetry/README.md#L49), [81](../../../src/hscaffold/module/telemetry/README.md#L81), [101-106](../../../src/hscaffold/module/telemetry/README.md#L101), [159](../../../src/hscaffold/module/telemetry/README.md#L159), [165-167](../../../src/hscaffold/module/telemetry/README.md#L165), [202](../../../src/hscaffold/module/telemetry/README.md#L202) | +13 | −7 |
| [`src/hscaffold/module/telemetry/telemetry.py`](../../../src/hscaffold/module/telemetry/telemetry.py) | Modified | [23-24](../../../src/hscaffold/module/telemetry/telemetry.py#L23), [43-45](../../../src/hscaffold/module/telemetry/telemetry.py#L43), [59](../../../src/hscaffold/module/telemetry/telemetry.py#L59), [96](../../../src/hscaffold/module/telemetry/telemetry.py#L96), [226](../../../src/hscaffold/module/telemetry/telemetry.py#L226), [233-238](../../../src/hscaffold/module/telemetry/telemetry.py#L233), [removed after 3](../../../src/hscaffold/module/telemetry/telemetry.py#L3), [removed after 21](../../../src/hscaffold/module/telemetry/telemetry.py#L21), [removed after 224](../../../src/hscaffold/module/telemetry/telemetry.py#L224) | +14 | −22 |
| [`src/hscaffold/module/telemetry/worker/__init__.py`](../../../src/hscaffold/module/telemetry/worker/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/telemetry/worker/factory/__init__.py`](../../../src/hscaffold/module/telemetry/worker/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/telemetry/worker/factory/factory.py`](../../../src/hscaffold/module/telemetry/worker/factory/factory.py) | Added | [1-60](../../../src/hscaffold/module/telemetry/worker/factory/factory.py#L1) | +60 | −0 |
| [`src/hscaffold/module/telemetry/worker/worker.py`](../../../src/hscaffold/module/telemetry/worker/worker.py) | Added | [1-100](../../../src/hscaffold/module/telemetry/worker/worker.py#L1) | +100 | −0 |
| [`tests/core/packaging/listing/factory/test_factory.py`](../../../tests/core/packaging/listing/factory/test_factory.py) | Added | [1-27](../../../tests/core/packaging/listing/factory/test_factory.py#L1) | +27 | −0 |
| [`tests/core/packaging/listing/test_listing.py`](../../../tests/core/packaging/listing/test_listing.py) | Added | [1-87](../../../tests/core/packaging/listing/test_listing.py#L1) | +87 | −0 |
| [`tests/module/qa/runner/doctor/probe/factory/test_factory.py`](../../../tests/module/qa/runner/doctor/probe/factory/test_factory.py) | Added | [1-35](../../../tests/module/qa/runner/doctor/probe/factory/test_factory.py#L1) | +35 | −0 |
| [`tests/module/qa/runner/doctor/probe/stand_in_proxy.py`](../../../tests/module/qa/runner/doctor/probe/stand_in_proxy.py) | Added | [1-41](../../../tests/module/qa/runner/doctor/probe/stand_in_proxy.py#L1) | +41 | −0 |
| [`tests/module/qa/runner/doctor/probe/test_probe.py`](../../../tests/module/qa/runner/doctor/probe/test_probe.py) | Added | [1-114](../../../tests/module/qa/runner/doctor/probe/test_probe.py#L1) | +114 | −0 |
| [`tests/module/qa/runner/doctor/test_doctor.py`](../../../tests/module/qa/runner/doctor/test_doctor.py) | Added | [1-77](../../../tests/module/qa/runner/doctor/test_doctor.py#L1) | +77 | −0 |
| [`tests/module/telemetry/telemetry/test_worker.py`](../../../tests/module/telemetry/telemetry/test_worker.py) | Added | [1-120](../../../tests/module/telemetry/telemetry/test_worker.py#L1) | +120 | −0 |
| [`tests/module/telemetry/worker/factory/test_factory.py`](../../../tests/module/telemetry/worker/factory/test_factory.py) | Added | [1-33](../../../tests/module/telemetry/worker/factory/test_factory.py#L1) | +33 | −0 |
| [`tests/module/telemetry/worker/test_worker.py`](../../../tests/module/telemetry/worker/test_worker.py) | Added | [1-135](../../../tests/module/telemetry/worker/test_worker.py#L1) | +135 | −0 |
| [`tests/packaging/marketplace/test_check.py`](../../../tests/packaging/marketplace/test_check.py) | Modified | [9](../../../tests/packaging/marketplace/test_check.py#L9), [159-164](../../../tests/packaging/marketplace/test_check.py#L159), [534-559](../../../tests/packaging/marketplace/test_check.py#L534) | +33 | −0 |
| [`tests/packaging/pypi/test_environment.py`](../../../tests/packaging/pypi/test_environment.py) | Modified | [10](../../../tests/packaging/pypi/test_environment.py#L10), [131-162](../../../tests/packaging/pypi/test_environment.py#L131) | +33 | −0 |
| **34 files** | | | **+1426** | **−91** |
<!-- /changes -->

- [`packaging/README.md`](../../../packaging/README.md), lines [`154-160`](../../../packaging/README.md#L154-L160): the listing is described as a runnable with its two outputs apart.
- [`packaging/marketplaces/README.md`](../../../packaging/marketplaces/README.md), lines [`131-135`](../../../packaging/marketplaces/README.md#L131-L135): the own check is described as a fixed command bounded by its timeout.
- [`packaging/marketplaces/check.py`](../../../packaging/marketplaces/check.py), lines [`425-451`](../../../packaging/marketplaces/check.py#L425-L451): `own_check` runs the validator through the engine's fixed command instead of `subprocess.run`.
- [`packaging/pypi/environment.py`](../../../packaging/pypi/environment.py), lines [`71-96`](../../../packaging/pypi/environment.py#L71-L96): the listing runs through the new runnable. A timeout now raises `TimeoutError`.
- [`src/hscaffold/core/README.md`](../../../src/hscaffold/core/README.md), lines [`43`](../../../src/hscaffold/core/README.md#L43) and [`155`](../../../src/hscaffold/core/README.md#L155): the new feature folder is listed.
- [`src/hscaffold/core/packaging/README.md`](../../../src/hscaffold/core/packaging/README.md) and the package files beside it: the new feature, with [`src/hscaffold/core/packaging/listing/listing.py`](../../../src/hscaffold/core/packaging/listing/listing.py) (the runnable, lines [`13-97`](../../../src/hscaffold/core/packaging/listing/listing.py#L13-L97)) and [`src/hscaffold/core/packaging/listing/factory/factory.py`](../../../src/hscaffold/core/packaging/listing/factory/factory.py) (lines [`13-46`](../../../src/hscaffold/core/packaging/listing/factory/factory.py#L13-L46)).
- [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md), lines [`210-213`](../../../src/hscaffold/module/qa/README.md#L210-L213) and [`822`](../../../src/hscaffold/module/qa/README.md#L822): the probe is described.
- [`src/hscaffold/module/qa/runner/doctor/doctor.py`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py), lines [`181-195`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L181-L195): the network exchange is removed from the doctor, which only runs the probe.
- [`src/hscaffold/module/qa/runner/doctor/probe/probe.py`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py) and [`src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py`](../../../src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py): the new probe (lines [`12-112`](../../../src/hscaffold/module/qa/runner/doctor/probe/probe.py#L12-L112)) and its factory (lines [`12-62`](../../../src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py#L12-L62)).
- [`src/hscaffold/module/telemetry/README.md`](../../../src/hscaffold/module/telemetry/README.md), lines [`101-106`](../../../src/hscaffold/module/telemetry/README.md#L101-L106): the worker is the thread's owner.
- [`src/hscaffold/module/telemetry/telemetry.py`](../../../src/hscaffold/module/telemetry/telemetry.py), lines [`225-238`](../../../src/hscaffold/module/telemetry/telemetry.py#L225-L238): the private delivery method is removed, a `worker` attribute is added and `delivery` is the worker's thread.
- [`src/hscaffold/module/telemetry/worker/worker.py`](../../../src/hscaffold/module/telemetry/worker/worker.py) and [`src/hscaffold/module/telemetry/worker/factory/factory.py`](../../../src/hscaffold/module/telemetry/worker/factory/factory.py): the new worker (lines [`15-100`](../../../src/hscaffold/module/telemetry/worker/worker.py#L15-L100)) and its factory (lines [`13-60`](../../../src/hscaffold/module/telemetry/worker/factory/factory.py#L13-L60)).
- Tests of the listing, the probe and the doctor: [`tests/core/packaging/listing/test_listing.py`](../../../tests/core/packaging/listing/test_listing.py), [`tests/core/packaging/listing/factory/test_factory.py`](../../../tests/core/packaging/listing/factory/test_factory.py), [`tests/module/qa/runner/doctor/probe/test_probe.py`](../../../tests/module/qa/runner/doctor/probe/test_probe.py), [`tests/module/qa/runner/doctor/probe/stand_in_proxy.py`](../../../tests/module/qa/runner/doctor/probe/stand_in_proxy.py), [`tests/module/qa/runner/doctor/probe/factory/test_factory.py`](../../../tests/module/qa/runner/doctor/probe/factory/test_factory.py) and [`tests/module/qa/runner/doctor/test_doctor.py`](../../../tests/module/qa/runner/doctor/test_doctor.py). They use real child processes and real local servers.
- Tests of telemetry: [`tests/module/telemetry/telemetry/test_worker.py`](../../../tests/module/telemetry/telemetry/test_worker.py), [`tests/module/telemetry/worker/test_worker.py`](../../../tests/module/telemetry/worker/test_worker.py) and [`tests/module/telemetry/worker/factory/test_factory.py`](../../../tests/module/telemetry/worker/factory/test_factory.py).
- Tests of packaging, extended in place: [`tests/packaging/marketplace/test_check.py`](../../../tests/packaging/marketplace/test_check.py), lines [`535-560`](../../../tests/packaging/marketplace/test_check.py#L535-L560), and [`tests/packaging/pypi/test_environment.py`](../../../tests/packaging/pypi/test_environment.py), lines [`133-162`](../../../tests/packaging/pypi/test_environment.py#L133-L162).

## 🧪 How to test it

```bash
uv run pytest tests/module/telemetry -n 2            # the worker and its wiring into Telemetry
uv run pytest tests/module/qa/runner/doctor -n 2     # the probe and the doctor
uv run pytest tests/core/packaging -n 2              # the registry listing and its factory
uv run pytest tests/packaging/pypi tests/packaging/marketplace -n 2   # the two packaging checks
uv run pytest tests/convention -n 2                  # the project's conventions
```

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): every check passed.
- [Merged onto develop](tests-evidences/onto-develop.txt): the checks ran on the ticket's changes merged onto `origin/develop` 6323460f5373.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): passed.
- [mypy](tests-evidences/mypy.txt): no issues found in 7923 source files.
- [pytest](tests-evidences/pytest.txt): 50914 passed, 61 skipped, 51 xfailed.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/core/README.md`](../../../src/hscaffold/core/README.md) | The new `packaging/` row of the feature table comes after `git/` and before `instruction/`, and the Structure tree puts it before `instruction/`. Neither is in alphabetical order. Move both into place (the tree was already out of order before this ticket). Owner: K17. |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Step 9 says the doctor only runs `ProxyProbe` "so one path serves every one-off agent call (D59)". The probe is not an agent call. D59 only says the doctor's probe becomes a runnable. Reword to match. Owner: K16. |
| [`packaging/marketplaces/README.md`](../../../packaging/marketplaces/README.md) | Step 7 says "The engine runs it as the orchestrator's fixed command". In fact [`packaging/marketplaces/check.py`](../../../packaging/marketplaces/check.py) builds the engine's `FixedCommand` class itself, and no orchestrator is involved. Reword. Owner: K18. |
| [`packaging/marketplaces/check.py`](../../../packaging/marketplaces/check.py) | `main()` logs to stderr at WARNING, so a failing or timed-out own check now also prints `FixedCommand`'s own warnings ('ended with exit code', 'Killing the fixed command'). Stdout and exit codes are unchanged. Record this in [IMPLEMENTATION.md](IMPLEMENTATION.md), or quieten the `FixedCommand` logger in `main()`, if the CI log must stay exactly as before. Owner: K14. |
| [`src/hscaffold/module/telemetry/worker/worker.py`](../../../src/hscaffold/module/telemetry/worker/worker.py) | When `Thread.start()` raises a RuntimeError, `run()` logs it at INFO and returns, and the inherited `execute()` then still logs 'Ran TelemetryWorker.' at INFO. Consider a `started` attribute, or logging the failure at WARNING, so that the log does not contradict itself. Owner: K08. |
| [`tests/module/qa/runner/doctor/test_doctor.py`](../../../tests/module/qa/runner/doctor/test_doctor.py) | This test under `tests/module/` imports `StandInServer` from `tests/e2e/qa/runner/egress/`. Move the shared stand-in to a common place when another module test needs it. Owner: K04. |
| [`src/hscaffold/core/packaging/README.md`](../../../src/hscaffold/core/packaging/README.md) | The fixed Delivers row is true now, but it still links REQ-T06-03 ("fixed commands run by the engine, their exit code deciding"), and this folder does not deliver that requirement in full: here the caller judges the exit code. When the README is next touched, say the row only serves REQ-T06-03, or point to the caller ([`packaging/pypi/environment.py`](../../../packaging/pypi/environment.py)) that decides on the code. Owner: K17. |
