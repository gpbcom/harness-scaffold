🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q1 Minimum Python version for PyPI installs

# ❓ Q1 Minimum Python version for PyPI installs

**Status:** ❓ open

## ❓ Question

Which Python versions must the PyPI package of `hscaffold` support?

## 💭 Why it matters

Teams installing with `uv tool` or `pipx` bring their own Python; the frozen binaries do not need one. The project the engine was extracted from uses Python 3.13.

## ⚖️ Options

- **3.11 and later (Proposed):** covers the Python of most current distributions and CI images, at the cost of a few newer features.
- 3.13 only: same as the source project, simplest, but excludes many machines.
- 3.12 and later: a middle ground.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬆️ [Up](README.md) · ➡️ [Q2 Dates and pace of the roadmap](q2-dates-and-pace-of-the-roadmap.md)
