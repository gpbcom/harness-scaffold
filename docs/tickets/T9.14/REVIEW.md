# 🎫 T9.14: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.14`

## 🆕 What changed

- Telemetry stays off unless two things hold: the optional `telemetry: true` key in `harness.yaml`, and a consent the person records on their own machine. Without the key, every command removes any old record, and it queues and sends nothing.
- `hscaffold telemetry on` prints every field of the event, with an example, and asks for a confirmation that defaults to no. If a teammate set the key by hand, the same statement and question come once, before the next interactive command. `telemetry off` writes the key as false and deletes the queue.
- The event is a frozen model of four fields: `command`, `outcome` (`ok`, `refused`, `failed`), `version` and `system`. Its patterns refuse paths, spaces and names, and no exception message repeats a refused value.
- `HscaffoldCommand.main` now runs every command through `Telemetry.guard`. The guard queues the event when the command ends. The next command delivers the queue from a daemon thread that nobody waits for, so a slow or unreachable collector changes neither the output nor the exit code.
- `HSCAFFOLD_TELEMETRY=off`, `CI` or an input that is no terminal turns everything off. The collector address comes only from `HSCAFFOLD_TELEMETRY_COLLECTOR`, which has no default.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. No key: no network call, nothing queued | `tests/telemetry/test_default.py` (every registered command with `--help`, real runs of `doctor` and `spec check`, a socket that refuses connections), `test_guard.py::test_with_no_key_no_file_is_created_in_the_home_folder` | ✅ Pass |
| 2. Turning on prints every field with an example, then asks | `tests/telemetry/test_agreement.py::test_the_four_fields_and_an_example_are_printed_before_the_question`, `test_a_key_put_on_by_hand_shows_the_statement_and_asks_before_anything_is_queued` | ✅ Pass |
| 3. The event holds only command, outcome, version and system | `tests/telemetry/test_content.py::test_the_body_holds_exactly_the_four_keys_with_the_expected_values`, `test_decision.py::test_an_event_holds_exactly_four_fields` | ✅ Pass |
| 4. Nothing planted, no code, no error text in the payload | `tests/telemetry/test_content.py::test_no_planted_text_is_in_the_body_or_the_headers`, `test_no_path_of_the_machine_is_in_the_body_or_the_headers` | ✅ Pass |
| 5. `HSCAFFOLD_TELEMETRY=off` or CI with no terminal sends nothing | `tests/telemetry/test_silence.py::test_the_variable_off_sends_nothing_and_deletes_the_queued_events`, `test_a_ci_run_with_no_terminal_sends_and_queues_nothing` | ✅ Pass |
| 6. A slow or unreachable collector changes nothing | `tests/telemetry/test_trouble.py` (closed port, 500 and 404, a collector delayed 10 s that the command does not wait for) | ✅ Pass |
| 7. Turning off: nothing sent, queue deleted | `tests/telemetry/test_silence.py::test_the_command_that_turns_telemetry_off_leaves_no_queued_event_for_the_next_command`, `test_turning_telemetry_off_twice_is_the_same_as_once` | ✅ Pass |
| 8. No new key: behaviour unchanged, existing tests pass | `tests-evidences/pytest.txt` (19358 passed). Only the schema field list gained `telemetry`, and one keyring fixture was isolated with no assertion changed | ✅ Pass |

## 🔦 Look at first

- **The privacy boundary:** `TelemetryEvent` and its patterns, and how `record_command` takes the name from `ctx.invoked_subcommand`, a registered name and never the person's input. Files: `src/hscaffold/model/module/telemetry/event/event.py`, `src/hscaffold/command/hscaffold.py`.
- **Never changing a command:** the three broad `except Exception` in `_begin`, `_end`, `record_command` and `_deliver`, and how the `finally` of `guard` reads the exit code. The delivery is held back until the command is named, so `telemetry off` never delivers what it turns off. File: `src/hscaffold/module/telemetry/telemetry.py`.
- **Consent per project and machine:** `TelemetryQueue` keys the record by the SHA-256 of the project path under `~/.hscaffold/telemetry/`, with an fcntl lock that the OS releases if the daemon thread is killed at exit. A refusal empties the events. Files: `src/hscaffold/module/telemetry/queue/queue.py`, `src/hscaffold/module/telemetry/consent/consent.py`.
- **The delivery:** one POST with a neutral User-Agent and a 5 s timeout. A 2xx answer drops exactly the events that were sent, and any failure is logged at INFO by its type only, never by address or body. File: `src/hscaffold/module/telemetry/delivery/delivery.py`.
- **The key in harness.yaml:** the model refuses anything but a boolean. `is_telemetry_on` never raises and never logs a value. `write_keys` refuses a non-boolean telemetry value. Files: `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/core/config/file.py`.

## 🧐 Assumptions accepted

- All the assumptions of TICKET.md and the plan are accepted. The layered location replaces `src/hscaffold/telemetry/` because D54 requires it. The machine consent on top of the key is stricter than the specifications. The collector has no default address. The adapters are left out of the event, as REQ-T01-08 lists four fields.
- The workers' assumptions are accepted. The keyring failures were test pollution, now isolated. The mypy errors are resolved. The model turns None into the default on load, while `write_keys` refuses a None value: the two serve different purposes.

## 🔜 Follow-ups

- The parent READMEs (`module/`, `model/`, `src/hscaffold/`) do not list the telemetry module yet ("five of the eight modules").
- The Notes of `TelemetryCommand` leave out exit code 1 for `SETelemetryBusyError`.
- Add a test that `write_keys` refuses a None telemetry value.
- `Telemetry` and `TelemetryConsentFlow` share `turn_on` and `turn_off` with no base class: rename the methods or add a base.
- Add one full run of a real command through `HscaffoldCommand.main`. The sessions copy its wiring today.
- Read `harness.yaml` once per run rather than up to five times when the key is on.
