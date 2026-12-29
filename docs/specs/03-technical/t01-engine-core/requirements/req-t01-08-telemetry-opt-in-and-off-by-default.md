🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-08 Telemetry, opt-in and off by default

# 📌 REQ-T01-08 Telemetry, opt-in and off by default

**Status:** ✅ specified

## 🗣️ Statement

The engine must send nothing about its use unless the person turns telemetry on, and when it is on, must send only the name of the command, its outcome, the engine's version and the operating system, never a line of code, a path, a name or a content.

## 💭 Why

[D50](../../../06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md) answers [Q5](../../../07-questions/q5-telemetry.md): the owner chose opt-in and off by default. The counts serve two things only: the head-to-head ([REQ-T11-06](../../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)) and the upkeep of the adapters, which chase vendors that change often.

## ☑️ Acceptance criteria

1. Given a project and a machine that never turned it on, when any command runs, then no network call is made for telemetry and nothing is queued.
2. Given `telemetry` (key of [I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)) or the command that turns it on, when the person turns it on, then the engine first prints every field it would send, with an example, and asks for a confirmation.
3. Given telemetry on, when a command ends, then the event holds only the command name, an outcome class (`ok`, `refused`, `failed`), the engine's version and the operating system family.
4. Given any event, when it is built, then it holds no code, no path, no repository or person name, no file content and no error text, and a test with a deliberately sensitive project proves it.
5. Given the environment variable `HSCAFFOLD_TELEMETRY=off` or a CI run with no terminal, when a command runs, then nothing is sent, whatever the file says.
6. Given the collector is unreachable or slow, when an event is sent, then the command's duration, output and exit code are unchanged.
7. Given the person turns telemetry off, when the next command runs, then nothing is sent and the queued events are deleted.
8. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Events sent with telemetry off: 0. Fields of an event outside the list above: 0. Change of a command's exit code caused by telemetry: 0.

## 🚦 Priority

Could.

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md), [T11 Documentation](../../../03-technical/t11-documentation/README.md) (the head-to-head), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md) (their upkeep).

## 🧪 Tests

`tests/telemetry/` runs each command with a local collector as a stand-in: off by default, on after confirmation, the field list, the environment variable, an unreachable collector. Run on the three systems ([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.14).

## ❓ Open questions

None.

---

⬅️ [REQ-T01-07 Packs from a Git repository, versioned, signed and pinned](req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-09 Errors and retries through ParamSpec decorators of `core`](req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)
