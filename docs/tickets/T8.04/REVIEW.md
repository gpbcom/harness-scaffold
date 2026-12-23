# 🎫 T8.04: Review note

**Verdict:** ✅ Approved (round 2, confirm fixes) · **Branch:** `feature/T8.04`

## 🆕 What changed

- Each run creates its own Docker or Podman network with `--internal`, named `<prefix>-<run ID>`, so the container has no route out. The network is removed when the run closes.
- The egress proxy now listens on the host's gateway address on that network, never on loopback. The container's HTTP_PROXY and HTTPS_PROXY point at that address, so the allowlist proxy is the only way out.
- A container that exits with a non-zero code, and any failure after the claim (network, proxy, spawn), is recorded as `aborted-env` with a `failure` sentence. The record never stays `running`, and the next delivery starts a new attempt.
- `hscaffold qa doctor` probes the same gateway path when a runtime is present. If the runtime cannot create the network, the doctor fails.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Doctor: allowed host reachable, other host refused | tests/e2e/qa/runner/doctor/test_doctor.py (including `test_with_a_runtime_the_proxy_path_goes_through_an_internal_network_that_is_removed`), tests-evidences/pytest.txt | ✅ Pass |
| 2. Canary found in no output | tests-evidences/pytest.txt (unchanged since round 1) | ✅ Pass |
| 3. Canary found: `aborted-isolation`, nothing filed | tests-evidences/pytest.txt (unchanged) | ✅ Pass |
| 4. Code file in export refused as `aborted-isolation` | tests-evidences/pytest.txt (unchanged) | ✅ Pass |
| 5. Checksum mismatch refused as `aborted-isolation` | tests-evidences/pytest.txt (unchanged) | ✅ Pass |
| 6. Same event twice gives one run | tests-evidences/pytest.txt; failed runs now restart (`test_a_failed_run_is_started_again_by_the_next_delivery`) | ✅ Pass |
| 7. New build gives a new run key | tests-evidences/pytest.txt (unchanged) | ✅ Pass |
| 8. No contract: degraded, never pass | tests-evidences/pytest.txt (unchanged) | ✅ Pass |
| 9. Ephemeral, non-root, no credential | tests/e2e/qa/runner/container/test_container.py (pinned command line with the run's network) | ✅ Pass |
| 10. Runtime missing names the runtime | tests-evidences/pytest.txt (unchanged) | ✅ Pass |

The full suite passes: 25519 passed and 30 skipped (tests-evidences/pytest.txt). mypy and ruff are clean.

## 🔦 Look at first

- **The isolation path:** in `src/hscaffold/module/qa/runner/run/run.py`, read `initialize` (network, then proxy on the gateway). Then read `src/hscaffold/module/qa/runner/container/network/network.py`: `--internal`, the gateway read, and `close` safe at any point.
- **The failure recording:** `_fail` and `close` in `run.py`. `close` aborts only a non-duplicate record that is still `running`, so it never overwrites another process's live run.
- **Portability:** the proxy binds to the gateway on the host. That works with rootful Docker and Podman on Linux. On Docker Desktop and rootless Podman, a run fails closed as `aborted-env`.

## 🧐 Assumptions accepted

- Every failure after the claim is stored as `aborted-env` with a `failure` sentence. Accepted as the conservative reading of UC-F8-03, but PROGRESS.md does not record it yet.
- The proxy runs on the host, on the network gateway, rather than in a sidecar. Accepted: the network has no route out and the run fails closed.

## 🔜 Follow-ups

- README step 2 has a spliced sentence that reads as if an aborted record starts nothing. Some lines of step 6 run past 120 characters.
- Record the `aborted-env` mapping as an assumption in PROGRESS.md.
- Document that Docker Desktop and rootless Podman are not supported, and add a real-runtime test that is skipped when no runtime is present.
- `RunnerNetwork._command`: kill the subprocess on timeout, and sanitise the release part of the network name.
- The doctor's fixed network name clashes when two doctors run at once or after a killed one.
