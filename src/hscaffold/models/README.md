# 🧱 `models/`

The engine's Pydantic models, by domain then entity (`models/config/`, `models/registry/`), with their enums and their
model exceptions. They validate and raise, never log, and import only `hscaffold.models` and `hscaffold.exceptions`:
the domains and modules above them read, write and act on them.

Specified in [D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) and the [repository layout](../../../docs/specs/03-technical/repository-layout.md). Filled from T0.06 and T0.07 of the [roadmap](../../../docs/specs/00-vision/roadmap/README.md) on.
