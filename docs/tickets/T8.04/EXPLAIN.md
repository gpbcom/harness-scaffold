# 🎫 T8.04: Isolated runner

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Runs a release's QA scenarios in an ephemeral, non-root container that has no route out except an allowlist proxy.
- Hands the container the specifications as a read-only export checked by checksum, and plants a canary in the code that no output may contain.
- Identifies a run by the hash of its inputs, so one event delivered twice gives one run, and labels a run degraded when the product has no test-environment contract.
- Adds `hscaffold qa doctor`, which proves one allowed host reachable, another refused, and the canary found in no output.

## 🏗️ How it works

1. **The command:** `hscaffold qa doctor` is a thin command class that calls the doctor module, in [`src/hscaffold/command/qa/doctor.py:17`](../../../src/hscaffold/command/qa/doctor.py#L17). The group is registered by [`src/hscaffold/command/qa/qa.py`](../../../src/hscaffold/command/qa/qa.py).
2. **The run key:** the inputs are dumped as sorted compact JSON and hashed, and the run ID is `<release>-<key>-a<attempt>`, in [`src/hscaffold/module/qa/runner/run/key/key.py:35`](../../../src/hscaffold/module/qa/runner/run/key/key.py#L35) and [`:49`](../../../src/hscaffold/module/qa/runner/run/key/key.py#L49).
3. **The claim:** under a file lock, the ledger returns a new running record, or `None` when the latest record is running or completed (unless forced). A failed record gives the next attempt, in [`src/hscaffold/module/qa/runner/run/ledger/ledger.py:173`](../../../src/hscaffold/module/qa/runner/run/ledger/ledger.py#L173).
4. **A duplicate does nothing:** `IsolatedRun.initialize` stores the existing record and returns before any file is written, in [`src/hscaffold/module/qa/runner/run/run.py:220`](../../../src/hscaffold/module/qa/runner/run/run.py#L220). The duplicate test is at [`run.py:144`](../../../src/hscaffold/module/qa/runner/run/run.py#L144).
5. **The export and the canary:** `_prepare` builds the read-only export, verifies its checksum, plants the canary and writes the deny rules, in [`run.py:195`](../../../src/hscaffold/module/qa/runner/run/run.py#L195). A code file or a checksum mismatch goes to `_abort` ([`run.py:159`](../../../src/hscaffold/module/qa/runner/run/run.py#L159)), which records `aborted-isolation` and writes the incident file. The export is in [`src/hscaffold/module/qa/runner/export/export.py:99`](../../../src/hscaffold/module/qa/runner/export/export.py#L99) and the canary in [`src/hscaffold/module/qa/runner/canary/canary.py:36`](../../../src/hscaffold/module/qa/runner/canary/canary.py#L36).
6. **The internal network:** `RunnerNetwork` runs `network create --internal`, then reads the gateway from `network inspect`, in [`src/hscaffold/module/qa/runner/container/network/network.py:126`](../../../src/hscaffold/module/qa/runner/container/network/network.py#L126). The network is named `<prefix>-<run ID>` in [`run.py:246`](../../../src/hscaffold/module/qa/runner/run/run.py#L246).
7. **The proxy on the gateway:** the egress proxy listens on that gateway address, never on loopback, in [`src/hscaffold/module/qa/runner/egress/proxy/proxy.py:250`](../../../src/hscaffold/module/qa/runner/egress/proxy/proxy.py#L250). It is built at [`run.py:249`](../../../src/hscaffold/module/qa/runner/run/run.py#L249) over the allowlist and the product's address, read by [`allowlist.py:113`](../../../src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py#L113).
8. **The container:** `command_line` builds the `run --rm --user ... --read-only --cap-drop ALL --network <run network>` command, with `HTTP_PROXY` and `HTTPS_PROXY` pointing at the proxy and the three mounts, in [`src/hscaffold/module/qa/runner/container/container.py:107`](../../../src/hscaffold/module/qa/runner/container/container.py#L107). `run` starts it with a filtered environment, so no credential reaches it ([`container.py:145`](../../../src/hscaffold/module/qa/runner/container/container.py#L145)).
9. **The outcome:** `IsolatedRun.run` scans the run folder for the canary (found: `aborted-isolation`), records a non-zero exit as `aborted-env` with a `failure` sentence through `_fail`, else writes `completed`, in [`run.py:256`](../../../src/hscaffold/module/qa/runner/run/run.py#L256) and [`run.py:183`](../../../src/hscaffold/module/qa/runner/run/run.py#L183).
10. **The close:** `close` stops the proxy, removes the network, removes the canary and the export, and marks a record still `running` as `aborted-env`, in [`run.py:286`](../../../src/hscaffold/module/qa/runner/run/run.py#L286). The network's own close is safe at any point ([`network.py:154`](../../../src/hscaffold/module/qa/runner/container/network/network.py#L154)).
11. **The doctor:** when a runtime exists it creates an internal network, binds a proxy to its gateway and checks one allowed and one refused host through it; with no runtime it probes on loopback and warns, in [`src/hscaffold/module/qa/runner/doctor/doctor.py:267`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L267).

```mermaid
sequenceDiagram
    participant R as IsolatedRun
    participant L as RunLedger
    participant N as RunnerNetwork
    participant P as EgressProxy
    participant C as RunnerContainer
    R->>L: claim(inputs)
    R->>R: export, checksum, canary
    R->>N: create --internal, read gateway
    R->>P: listen on the gateway
    R->>C: run on the network, proxy in HTTP_PROXY
    C->>P: every outbound request
    R->>R: scan for the canary, record the outcome
    R->>P: close
    R->>N: rm
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [54](../../../src/hscaffold/command/README.md#L54), [643-654](../../../src/hscaffold/command/README.md#L643), [679](../../../src/hscaffold/command/README.md#L679), [690-691](../../../src/hscaffold/command/README.md#L690), [724](../../../src/hscaffold/command/README.md#L724), [726](../../../src/hscaffold/command/README.md#L726), [728](../../../src/hscaffold/command/README.md#L728), [768-769](../../../src/hscaffold/command/README.md#L768), [974-976](../../../src/hscaffold/command/README.md#L974) | +24 | −5 |
| [`src/hscaffold/command/qa/doctor.py`](../../../src/hscaffold/command/qa/doctor.py) | Added | [1-69](../../../src/hscaffold/command/qa/doctor.py#L1) | +69 | −0 |
| [`src/hscaffold/command/qa/qa.py`](../../../src/hscaffold/command/qa/qa.py) | Modified | [5](../../../src/hscaffold/command/qa/qa.py#L5), [11-12](../../../src/hscaffold/command/qa/qa.py#L11), [16](../../../src/hscaffold/command/qa/qa.py#L16), [22](../../../src/hscaffold/command/qa/qa.py#L22), [26](../../../src/hscaffold/command/qa/qa.py#L26), [38](../../../src/hscaffold/command/qa/qa.py#L38), [40](../../../src/hscaffold/command/qa/qa.py#L40), [46-53](../../../src/hscaffold/command/qa/qa.py#L46), [62](../../../src/hscaffold/command/qa/qa.py#L62) | +17 | −3 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [54](../../../src/hscaffold/conf/README.md#L54), [118-133](../../../src/hscaffold/conf/README.md#L118) | +17 | −0 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [7518-7529](../../../src/hscaffold/conf/app.yaml#L7518) | +12 | −0 |
| [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) | Modified | [49](../../../src/hscaffold/model/module/qa/README.md#L49), [91-94](../../../src/hscaffold/model/module/qa/README.md#L91), [293-295](../../../src/hscaffold/model/module/qa/README.md#L293) | +8 | −0 |
| [`src/hscaffold/model/module/qa/runner/__init__.py`](../../../src/hscaffold/model/module/qa/runner/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/runner/enums.py`](../../../src/hscaffold/model/module/qa/runner/enums.py) | Added | [1-36](../../../src/hscaffold/model/module/qa/runner/enums.py#L1) | +36 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/__init__.py`](../../../src/hscaffold/model/module/qa/runner/run/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/input/__init__.py`](../../../src/hscaffold/model/module/qa/runner/run/input/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/input/exception/__init__.py`](../../../src/hscaffold/model/module/qa/runner/run/input/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/qa/runner/run/input/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/input/exception/run_input_exceptions.py`](../../../src/hscaffold/model/module/qa/runner/run/input/exception/run_input_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/qa/runner/run/input/exception/run_input_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/input/input.py`](../../../src/hscaffold/model/module/qa/runner/run/input/input.py) | Added | [1-136](../../../src/hscaffold/model/module/qa/runner/run/input/input.py#L1) | +136 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/record/__init__.py`](../../../src/hscaffold/model/module/qa/runner/run/record/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/record/exception/__init__.py`](../../../src/hscaffold/model/module/qa/runner/run/record/exception/__init__.py) | Added | [1-31](../../../src/hscaffold/model/module/qa/runner/run/record/exception/__init__.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/record/exception/run_record_exceptions.py`](../../../src/hscaffold/model/module/qa/runner/run/record/exception/run_record_exceptions.py) | Added | [1-51](../../../src/hscaffold/model/module/qa/runner/run/record/exception/run_record_exceptions.py#L1) | +51 | −0 |
| [`src/hscaffold/model/module/qa/runner/run/record/record.py`](../../../src/hscaffold/model/module/qa/runner/run/record/record.py) | Added | [1-284](../../../src/hscaffold/model/module/qa/runner/run/record/record.py#L1) | +284 | −0 |
| [`src/hscaffold/model/module/qa/runner/settings/__init__.py`](../../../src/hscaffold/model/module/qa/runner/settings/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/runner/settings/exception/__init__.py`](../../../src/hscaffold/model/module/qa/runner/settings/exception/__init__.py) | Added | [1-27](../../../src/hscaffold/model/module/qa/runner/settings/exception/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/qa/runner/settings/exception/runner_settings_exceptions.py`](../../../src/hscaffold/model/module/qa/runner/settings/exception/runner_settings_exceptions.py) | Added | [1-43](../../../src/hscaffold/model/module/qa/runner/settings/exception/runner_settings_exceptions.py#L1) | +43 | −0 |
| [`src/hscaffold/model/module/qa/runner/settings/settings.py`](../../../src/hscaffold/model/module/qa/runner/settings/settings.py) | Added | [1-249](../../../src/hscaffold/model/module/qa/runner/settings/settings.py#L1) | +249 | −0 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [8](../../../src/hscaffold/module/qa/README.md#L8), [16-20](../../../src/hscaffold/module/qa/README.md#L16), [24](../../../src/hscaffold/module/qa/README.md#L24), [28-29](../../../src/hscaffold/module/qa/README.md#L28), [31-32](../../../src/hscaffold/module/qa/README.md#L31), [39](../../../src/hscaffold/module/qa/README.md#L39), [68](../../../src/hscaffold/module/qa/README.md#L68), [74-75](../../../src/hscaffold/module/qa/README.md#L74), [123-124](../../../src/hscaffold/module/qa/README.md#L123), [129-221](../../../src/hscaffold/module/qa/README.md#L129), [434-435](../../../src/hscaffold/module/qa/README.md#L434), [471-477](../../../src/hscaffold/module/qa/README.md#L471), [497-515](../../../src/hscaffold/module/qa/README.md#L497), [540-543](../../../src/hscaffold/module/qa/README.md#L540) | +142 | −17 |
| [`src/hscaffold/module/qa/runner/__init__.py`](../../../src/hscaffold/module/qa/runner/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/canary/__init__.py`](../../../src/hscaffold/module/qa/runner/canary/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/canary/canary.py`](../../../src/hscaffold/module/qa/runner/canary/canary.py) | Added | [1-90](../../../src/hscaffold/module/qa/runner/canary/canary.py#L1) | +90 | −0 |
| [`src/hscaffold/module/qa/runner/container/__init__.py`](../../../src/hscaffold/module/qa/runner/container/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/container/container.py`](../../../src/hscaffold/module/qa/runner/container/container.py) | Added | [1-173](../../../src/hscaffold/module/qa/runner/container/container.py#L1) | +173 | −0 |
| [`src/hscaffold/module/qa/runner/container/factory/__init__.py`](../../../src/hscaffold/module/qa/runner/container/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/container/factory/factory.py`](../../../src/hscaffold/module/qa/runner/container/factory/factory.py) | Added | [1-90](../../../src/hscaffold/module/qa/runner/container/factory/factory.py#L1) | +90 | −0 |
| [`src/hscaffold/module/qa/runner/container/network/__init__.py`](../../../src/hscaffold/module/qa/runner/container/network/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/container/network/factory/__init__.py`](../../../src/hscaffold/module/qa/runner/container/network/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/container/network/factory/factory.py`](../../../src/hscaffold/module/qa/runner/container/network/factory/factory.py) | Added | [1-54](../../../src/hscaffold/module/qa/runner/container/network/factory/factory.py#L1) | +54 | −0 |
| [`src/hscaffold/module/qa/runner/container/network/network.py`](../../../src/hscaffold/module/qa/runner/container/network/network.py) | Added | [1-164](../../../src/hscaffold/module/qa/runner/container/network/network.py#L1) | +164 | −0 |
| [`src/hscaffold/module/qa/runner/container/runtime/__init__.py`](../../../src/hscaffold/module/qa/runner/container/runtime/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/container/runtime/runtime.py`](../../../src/hscaffold/module/qa/runner/container/runtime/runtime.py) | Added | [1-60](../../../src/hscaffold/module/qa/runner/container/runtime/runtime.py#L1) | +60 | −0 |
| [`src/hscaffold/module/qa/runner/doctor/__init__.py`](../../../src/hscaffold/module/qa/runner/doctor/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/doctor/doctor.py`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py) | Added | [1-308](../../../src/hscaffold/module/qa/runner/doctor/doctor.py#L1) | +308 | −0 |
| [`src/hscaffold/module/qa/runner/egress/__init__.py`](../../../src/hscaffold/module/qa/runner/egress/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/egress/allowlist/__init__.py`](../../../src/hscaffold/module/qa/runner/egress/allowlist/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py`](../../../src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py) | Added | [1-130](../../../src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py#L1) | +130 | −0 |
| [`src/hscaffold/module/qa/runner/egress/proxy/__init__.py`](../../../src/hscaffold/module/qa/runner/egress/proxy/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/egress/proxy/factory/__init__.py`](../../../src/hscaffold/module/qa/runner/egress/proxy/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/egress/proxy/factory/factory.py`](../../../src/hscaffold/module/qa/runner/egress/proxy/factory/factory.py) | Added | [1-51](../../../src/hscaffold/module/qa/runner/egress/proxy/factory/factory.py#L1) | +51 | −0 |
| [`src/hscaffold/module/qa/runner/egress/proxy/proxy.py`](../../../src/hscaffold/module/qa/runner/egress/proxy/proxy.py) | Added | [1-283](../../../src/hscaffold/module/qa/runner/egress/proxy/proxy.py#L1) | +283 | −0 |
| [`src/hscaffold/module/qa/runner/exception/__init__.py`](../../../src/hscaffold/module/qa/runner/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/module/qa/runner/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/module/qa/runner/exception/qa_runner_errors.py`](../../../src/hscaffold/module/qa/runner/exception/qa_runner_errors.py) | Added | [1-100](../../../src/hscaffold/module/qa/runner/exception/qa_runner_errors.py#L1) | +100 | −0 |
| [`src/hscaffold/module/qa/runner/export/__init__.py`](../../../src/hscaffold/module/qa/runner/export/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/export/export.py`](../../../src/hscaffold/module/qa/runner/export/export.py) | Added | [1-173](../../../src/hscaffold/module/qa/runner/export/export.py#L1) | +173 | −0 |
| [`src/hscaffold/module/qa/runner/image/Dockerfile`](../../../src/hscaffold/module/qa/runner/image/Dockerfile) | Added | [1-6](../../../src/hscaffold/module/qa/runner/image/Dockerfile#L1) | +6 | −0 |
| [`src/hscaffold/module/qa/runner/image/egress-allowlist.txt`](../../../src/hscaffold/module/qa/runner/image/egress-allowlist.txt) | Added | [1-5](../../../src/hscaffold/module/qa/runner/image/egress-allowlist.txt#L1) | +5 | −0 |
| [`src/hscaffold/module/qa/runner/run/__init__.py`](../../../src/hscaffold/module/qa/runner/run/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/run/factory/__init__.py`](../../../src/hscaffold/module/qa/runner/run/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/run/factory/factory.py`](../../../src/hscaffold/module/qa/runner/run/factory/factory.py) | Added | [1-101](../../../src/hscaffold/module/qa/runner/run/factory/factory.py#L1) | +101 | −0 |
| [`src/hscaffold/module/qa/runner/run/incident/__init__.py`](../../../src/hscaffold/module/qa/runner/run/incident/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/run/incident/incident.py`](../../../src/hscaffold/module/qa/runner/run/incident/incident.py) | Added | [1-60](../../../src/hscaffold/module/qa/runner/run/incident/incident.py#L1) | +60 | −0 |
| [`src/hscaffold/module/qa/runner/run/key/__init__.py`](../../../src/hscaffold/module/qa/runner/run/key/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/run/key/key.py`](../../../src/hscaffold/module/qa/runner/run/key/key.py) | Added | [1-59](../../../src/hscaffold/module/qa/runner/run/key/key.py#L1) | +59 | −0 |
| [`src/hscaffold/module/qa/runner/run/ledger/__init__.py`](../../../src/hscaffold/module/qa/runner/run/ledger/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/run/ledger/ledger.py`](../../../src/hscaffold/module/qa/runner/run/ledger/ledger.py) | Added | [1-202](../../../src/hscaffold/module/qa/runner/run/ledger/ledger.py#L1) | +202 | −0 |
| [`src/hscaffold/module/qa/runner/run/run.py`](../../../src/hscaffold/module/qa/runner/run/run.py) | Added | [1-297](../../../src/hscaffold/module/qa/runner/run/run.py#L1) | +297 | −0 |
| [`src/hscaffold/module/qa/runner/settings/__init__.py`](../../../src/hscaffold/module/qa/runner/settings/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/settings/settings.py`](../../../src/hscaffold/module/qa/runner/settings/settings.py) | Added | [1-68](../../../src/hscaffold/module/qa/runner/settings/settings.py#L1) | +68 | −0 |
| [`tests/command/qa/test_doctor.py`](../../../tests/command/qa/test_doctor.py) | Added | [1-70](../../../tests/command/qa/test_doctor.py#L1) | +70 | −0 |
| [`tests/command/qa/test_qa.py`](../../../tests/command/qa/test_qa.py) | Modified | [3](../../../tests/command/qa/test_qa.py#L3), [7](../../../tests/command/qa/test_qa.py#L7), [37-54](../../../tests/command/qa/test_qa.py#L37) | +20 | −0 |
| [`tests/e2e/qa/runner/canary/test_canary.py`](../../../tests/e2e/qa/runner/canary/test_canary.py) | Added | [1-66](../../../tests/e2e/qa/runner/canary/test_canary.py#L1) | +66 | −0 |
| [`tests/e2e/qa/runner/container/runtime/test_runtime.py`](../../../tests/e2e/qa/runner/container/runtime/test_runtime.py) | Added | [1-29](../../../tests/e2e/qa/runner/container/runtime/test_runtime.py#L1) | +29 | −0 |
| [`tests/e2e/qa/runner/container/test_container.py`](../../../tests/e2e/qa/runner/container/test_container.py) | Added | [1-87](../../../tests/e2e/qa/runner/container/test_container.py#L1) | +87 | −0 |
| [`tests/e2e/qa/runner/doctor/test_doctor.py`](../../../tests/e2e/qa/runner/doctor/test_doctor.py) | Added | [1-130](../../../tests/e2e/qa/runner/doctor/test_doctor.py#L1) | +130 | −0 |
| [`tests/e2e/qa/runner/egress/allowlist/test_allowlist.py`](../../../tests/e2e/qa/runner/egress/allowlist/test_allowlist.py) | Added | [1-56](../../../tests/e2e/qa/runner/egress/allowlist/test_allowlist.py#L1) | +56 | −0 |
| [`tests/e2e/qa/runner/egress/proxy/test_proxy.py`](../../../tests/e2e/qa/runner/egress/proxy/test_proxy.py) | Added | [1-133](../../../tests/e2e/qa/runner/egress/proxy/test_proxy.py#L1) | +133 | −0 |
| [`tests/e2e/qa/runner/egress/stand_in_server.py`](../../../tests/e2e/qa/runner/egress/stand_in_server.py) | Added | [1-57](../../../tests/e2e/qa/runner/egress/stand_in_server.py#L1) | +57 | −0 |
| [`tests/e2e/qa/runner/exception/test_runner_errors.py`](../../../tests/e2e/qa/runner/exception/test_runner_errors.py) | Added | [1-76](../../../tests/e2e/qa/runner/exception/test_runner_errors.py#L1) | +76 | −0 |
| [`tests/e2e/qa/runner/export/test_export.py`](../../../tests/e2e/qa/runner/export/test_export.py) | Added | [1-165](../../../tests/e2e/qa/runner/export/test_export.py#L1) | +165 | −0 |
| [`tests/e2e/qa/runner/run/failure/test_failure.py`](../../../tests/e2e/qa/runner/run/failure/test_failure.py) | Added | [1-42](../../../tests/e2e/qa/runner/run/failure/test_failure.py#L1) | +42 | −0 |
| [`tests/e2e/qa/runner/run/helpers.py`](../../../tests/e2e/qa/runner/run/helpers.py) | Added | [1-102](../../../tests/e2e/qa/runner/run/helpers.py#L1) | +102 | −0 |
| [`tests/e2e/qa/runner/run/key/test_key.py`](../../../tests/e2e/qa/runner/run/key/test_key.py) | Added | [1-54](../../../tests/e2e/qa/runner/run/key/test_key.py#L1) | +54 | −0 |
| [`tests/e2e/qa/runner/run/ledger/test_ledger.py`](../../../tests/e2e/qa/runner/run/ledger/test_ledger.py) | Added | [1-118](../../../tests/e2e/qa/runner/run/ledger/test_ledger.py#L1) | +118 | −0 |
| [`tests/e2e/qa/runner/run/network/test_network.py`](../../../tests/e2e/qa/runner/run/network/test_network.py) | Added | [1-78](../../../tests/e2e/qa/runner/run/network/test_network.py#L1) | +78 | −0 |
| [`tests/e2e/qa/runner/run/test_degraded.py`](../../../tests/e2e/qa/runner/run/test_degraded.py) | Added | [1-36](../../../tests/e2e/qa/runner/run/test_degraded.py#L1) | +36 | −0 |
| [`tests/e2e/qa/runner/run/test_identity.py`](../../../tests/e2e/qa/runner/run/test_identity.py) | Added | [1-54](../../../tests/e2e/qa/runner/run/test_identity.py#L1) | +54 | −0 |
| [`tests/e2e/qa/runner/run/test_isolation.py`](../../../tests/e2e/qa/runner/run/test_isolation.py) | Added | [1-120](../../../tests/e2e/qa/runner/run/test_isolation.py#L1) | +120 | −0 |
| [`tests/e2e/qa/runner/run/test_runtime.py`](../../../tests/e2e/qa/runner/run/test_runtime.py) | Added | [1-22](../../../tests/e2e/qa/runner/run/test_runtime.py#L1) | +22 | −0 |
| [`tests/e2e/qa/runner/settings/test_settings.py`](../../../tests/e2e/qa/runner/settings/test_settings.py) | Added | [1-68](../../../tests/e2e/qa/runner/settings/test_settings.py#L1) | +68 | −0 |
| [`tests/e2e/qa/runner/stand_in_runtime.py`](../../../tests/e2e/qa/runner/stand_in_runtime.py) | Added | [1-32](../../../tests/e2e/qa/runner/stand_in_runtime.py#L1) | +32 | −0 |
| [`tests/model/module/qa/runner/run/input/test_input.py`](../../../tests/model/module/qa/runner/run/input/test_input.py) | Added | [1-131](../../../tests/model/module/qa/runner/run/input/test_input.py#L1) | +131 | −0 |
| [`tests/model/module/qa/runner/run/record/test_record.py`](../../../tests/model/module/qa/runner/run/record/test_record.py) | Added | [1-232](../../../tests/model/module/qa/runner/run/record/test_record.py#L1) | +232 | −0 |
| [`tests/model/module/qa/runner/settings/test_settings.py`](../../../tests/model/module/qa/runner/settings/test_settings.py) | Added | [1-180](../../../tests/model/module/qa/runner/settings/test_settings.py#L1) | +180 | −0 |
| [`tests/model/module/qa/runner/test_enums.py`](../../../tests/model/module/qa/runner/test_enums.py) | Added | [1-39](../../../tests/model/module/qa/runner/test_enums.py#L1) | +39 | −0 |
| **88 files** | | | **+5884** | **−25** |
<!-- /changes -->

- [`src/hscaffold/model/module/qa/runner/`](../../../src/hscaffold/model/module/qa/runner/): the Pydantic models of the run input, the run record, the runner settings and the enums, with their exceptions. The record carries the `failure` sentence used for `aborted-env`.
- [`src/hscaffold/module/qa/runner/run/`](../../../src/hscaffold/module/qa/runner/run/): the run key, the ledger, the incident file, `IsolatedRun` and its factory. The failure recording is in [`run.py:183-193`](../../../src/hscaffold/module/qa/runner/run/run.py#L183-L193) and [`run.py:286-297`](../../../src/hscaffold/module/qa/runner/run/run.py#L286-L297).
- [`src/hscaffold/module/qa/runner/container/`](../../../src/hscaffold/module/qa/runner/container/): the container, its runtime finder and the new `network/` folder with `RunnerNetwork` and its factory. The container takes the network name as an argument ([`container.py:47`](../../../src/hscaffold/module/qa/runner/container/container.py#L47)).
- [`src/hscaffold/module/qa/runner/egress/`](../../../src/hscaffold/module/qa/runner/egress/): the allowlist and the asyncio proxy with its factory.
- [`src/hscaffold/module/qa/runner/export/export.py`](../../../src/hscaffold/module/qa/runner/export/export.py), [`canary/canary.py`](../../../src/hscaffold/module/qa/runner/canary/canary.py): the read-only checked export and the canary.
- [`src/hscaffold/module/qa/runner/doctor/doctor.py`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py) and [`src/hscaffold/command/qa/doctor.py`](../../../src/hscaffold/command/qa/doctor.py), [`qa.py`](../../../src/hscaffold/command/qa/qa.py): the doctor and its command.
- [`src/hscaffold/module/qa/runner/image/Dockerfile`](../../../src/hscaffold/module/qa/runner/image/Dockerfile), [`egress-allowlist.txt`](../../../src/hscaffold/module/qa/runner/image/egress-allowlist.txt): the runner image and the shipped allowlist, which holds comments only.
- [`src/hscaffold/module/qa/runner/exception/qa_runner_errors.py`](../../../src/hscaffold/module/qa/runner/exception/qa_runner_errors.py), [`settings/settings.py`](../../../src/hscaffold/module/qa/runner/settings/settings.py), [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml): the error family, the settings reader and the `qa-runner` section.
- [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md), [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md), [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md): the READMEs, including "How a run is isolated".
- [`tests/e2e/qa/runner/`](../../../tests/e2e/qa/runner/): the end-to-end tests. [`stand_in_runtime.py`](../../../tests/e2e/qa/runner/stand_in_runtime.py) is a real stand-in container runtime process that logs each call and answers `network create`, `inspect` and `rm`. [`run/network/test_network.py`](../../../tests/e2e/qa/runner/run/network/test_network.py) and [`run/failure/test_failure.py`](../../../tests/e2e/qa/runner/run/failure/test_failure.py) pin the network order and the failure recording.
- [`tests/model/module/qa/runner/`](../../../tests/model/module/qa/runner/), [`tests/command/qa/`](../../../tests/command/qa/): the model and command tests.

## 🧪 How to test it

```bash
uv run pytest tests/e2e/qa/runner -n 2
uv run pytest tests/model/module/qa/runner tests/command/qa -n 2
uv run mypy src/hscaffold
uv run ruff check src tests
```

The first shows the run, the isolation incidents, the network order and the doctor against a stand-in runtime.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 25519 passed, 30 skipped.
- [mypy](tests-evidences/mypy.txt) and [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [Merged onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md), [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- A failure after the claim (a non-zero container exit, a network, proxy or spawn failure, or a run closed while still running) is recorded as `aborted-env` with a `failure` sentence. Accepted as the conservative reading of UC-F8-03's "marked aborted with its reason"; it still has to be written in PROGRESS.md.
- The proxy runs on the host, bound to the gateway of the run's internal network, rather than in a sidecar container. Accepted: the container has no route out, and where the gateway cannot be bound the run fails closed.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/model/module/qa/runner/run/input/input.py`](../../../src/hscaffold/model/module/qa/runner/run/input/input.py), [`tests/model/module/qa/runner/run/input/test_input.py`](../../../tests/model/module/qa/runner/run/input/test_input.py) | `release` only has to match `^\S+$` and becomes the run folder name, so `../../x` writes outside the runs folder. Restrict `release` (and `build`) to a safe pattern with no path separator and no `..`. |
| [`src/hscaffold/module/qa/runner/doctor/doctor.py`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py), [`image/egress-allowlist.txt`](../../../src/hscaffold/module/qa/runner/image/egress-allowlist.txt), [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | The shipped allowlist holds comments only, so `hscaffold qa doctor` without `--allowlist` always exits 1. Probe the product's address once `qa.target.url` exists, or say in the help and README that the doctor needs an allowlist with one host. |
| [`src/hscaffold/command/qa/qa.py`](../../../src/hscaffold/command/qa/qa.py), [`tests/command/qa/test_qa.py`](../../../tests/command/qa/test_qa.py) | `QaCommand` subclasses `LifecycleCommand` and its `callback()` returns the doctor's callback, which means nothing for a group. Keep the group a plain registrar, or give it a callback of its own. |
| [`src/hscaffold/module/qa/runner/export/export.py`](../../../src/hscaffold/module/qa/runner/export/export.py) | An existing export target is refused with the reason `code-file`, which misleads the incident file. Use another reason or a plain error. Make `FILE_MODE` and the other modes `ClassVar[int]`. |
| [`src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py`](../../../src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py), [`proxy/proxy.py`](../../../src/hscaffold/module/qa/runner/egress/proxy/proxy.py) | `allows()` reads and parses the allowlist on every proxied connection. Read it once when the proxy initialises. An unreadable entry raised inside a connection task is never reported. |
| [`src/hscaffold/module/qa/runner/run/ledger/ledger.py`](../../../src/hscaffold/module/qa/runner/run/ledger/ledger.py) | A failed write raises `SEQaRunnerLedgerUnreadable` through `_unreadable`. Name the error and helper for both directions, or add an unwritable error. |
| [`src/hscaffold/module/qa/runner/image/Dockerfile`](../../../src/hscaffold/module/qa/runner/image/Dockerfile), [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Nothing builds `hscaffold-qa-runner:latest`, and the image has no entrypoint. Document the build, or build it in `initialize`. |
| [`src/hscaffold/module/qa/runner/canary/canary.py`](../../../src/hscaffold/module/qa/runner/canary/canary.py) | The canary uses one fixed file name, so two runs on one code folder overwrite and remove each other's canary. Name it per run, or refuse to plant over an existing one. |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | In "How a run is isolated", step 2, two sentences were spliced and read as if an aborted record starts nothing. Move "nothing starts and the stored record is returned" back after "the event is a duplicate". Rewrap the lines of step 6 past 120 characters. |
| [`docs/tickets/T8.04/PROGRESS.md`](../../../docs/tickets/T8.04/PROGRESS.md) | Record as an assumption that a non-zero container exit, a network or proxy failure, and a run closed while `running` are stored as `aborted-env` with a `failure` sentence. UC-F8-03 names only `aborted` with its reason. |
| [`src/hscaffold/module/qa/runner/container/network/network.py`](../../../src/hscaffold/module/qa/runner/container/network/network.py), [`tests/e2e/qa/runner/run/network/test_network.py`](../../../tests/e2e/qa/runner/run/network/test_network.py) | The proxy binds to the gateway on the host, which works on Linux rootful Docker and Podman. On Docker Desktop and rootless Podman every run aborts as `aborted-env` (safe, it fails closed). Name these setups in the README and add a real-runtime test, skipped when none is present. |
| [`src/hscaffold/module/qa/runner/container/network/network.py`](../../../src/hscaffold/module/qa/runner/container/network/network.py) | `_command` does not kill the subprocess when `wait_for` times out. Kill and wait for it. The network name embeds the run ID, whose release part is `\S+`, so characters the runtime refuses (such as `+` or `/`) abort the run. Sanitise the release part. |
| [`src/hscaffold/module/qa/runner/doctor/doctor.py`](../../../src/hscaffold/module/qa/runner/doctor/doctor.py) | The doctor always uses the fixed network name `<prefix>-doctor`. Two doctors at once, or a network left by a killed one, make `network create` fail. Add a unique suffix, or remove a stale network first. |
