# 🎫 T9.14: Telemetry, opt-in and off by default

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.14](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S23](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23), no fixed dates (sprints are ordering groups): The four package channels and the opt-in telemetry
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the seven channels and checks of T10, from the binaries to the one pipeline

## 🔭 What it delivers

- A `telemetry` key of `harness.yaml`, off unless the person turns it on, as [REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) states.
- Telemetry that counts only commands and outcomes, never code, a path, a name or a content, in `src/hscaffold/telemetry/`, as [D50](../../specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md) decides.
- A statement of every field it would send, shown before anything is sent, as [REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criterion 2 states.
- Tests in `tests/telemetry/` that run each command with a local collector as a stand-in.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-08: Telemetry, opt-in and off by default](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)
- [📜 D50: Telemetry, opt-in and off by default](../../specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T01-02: `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): lists the `telemetry` key, "Whether telemetry is on, off by default (Proposed)".
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md): the technical capability that holds REQ-T01-08.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a package and a key of a command line engine, and no front end.

## 📊 Budgets touched

- [🕶️ Privacy](../../specs/05-non-functional/privacy.md#measure): network connections opened by a command that needs none: 0, and telemetry calls with telemetry off: 0.

## ☑️ Acceptance criteria

1. **Given** no `telemetry` key and a machine that never turned it on, **when** any command runs, **then** no network call is made for telemetry and nothing is queued, shown by a test that fails on one. ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md))
2. **Given** the person turns telemetry on, **when** it is turned on, **then** the engine first prints every field it would send, with an example, and asks for a confirmation. ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md))
3. **Given** telemetry on, **when** a sample run ends, **then** the event holds only the command name, an outcome class (`ok`, `refused`, `failed`), the engine's version and the operating system family. ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](../../specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md))
4. **Given** a project with a planted path, name and file content, **when** an event is built, **then** none of them is in the payload, and it holds no code, no error text. ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md))
5. **Given** `HSCAFFOLD_TELEMETRY=off` (Proposed name) or a CI run with no terminal, **when** a command runs, **then** nothing is sent, whatever the file says. ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md))
6. **Given** the collector is unreachable or slow, **when** an event is sent, **then** the command's duration, output and exit code are unchanged. ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md))
7. **Given** the person turns telemetry off, **when** the next command runs, **then** nothing is sent and the queued events are deleted. ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md))
8. **Given** a project that sets none of the new keys, **when** it runs, **then** today's behaviour is unchanged and the existing tests pass as they are. ([REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](../../specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md))

## 🚫 Out of scope

- The head-to-head that the counts feed, see [T9.15](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The statement of telemetry in the user manual, see [T9.08](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the requirement and the decision that state them.
- The `telemetry` key, the name `HSCAFFOLD_TELEMETRY`, the outcome classes and the operating system family are Proposed in the specifications; the ticket keeps them as written there.
- [Privacy](../../specs/05-non-functional/privacy.md) NFR-PRIV-01 still says "no telemetry" (Proposed, before D50); the ticket follows the later decision D50 and treats the budget as zero calls with telemetry off.
- The address of the collector is not stated in the specifications; tests use a local stand-in and the ticket sets no production address.
- The ticket graph gives T9.14 no prerequisite ticket.
