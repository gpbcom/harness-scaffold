🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q4 Code signing of the binaries

# ❓ Q4 Code signing of the binaries

**Status:** ❓ open

## ❓ Question

Are the binaries signed (Apple notarisation, Windows Authenticode), and who pays for the certificates?

## 💭 Why it matters

Unsigned binaries trigger Gatekeeper and SmartScreen warnings; signing needs paid developer accounts and secrets in CI.

## ⚖️ Options

- **Checksums and Sigstore signatures for every artefact first, platform signing once the owner opens the accounts (Proposed).**
- Platform signing from 1.0.
- No signing.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬅️ [Q3 How Harness-Scaffold is built before it can build itself](q3-bootstrap-before-the-engine-builds-itself.md) · ⬆️ [Up](README.md) · ➡️ [Q5 Telemetry](q5-telemetry.md)
