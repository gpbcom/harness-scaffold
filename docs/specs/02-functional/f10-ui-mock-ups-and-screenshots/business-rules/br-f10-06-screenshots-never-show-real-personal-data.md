🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F10-06 Screenshots never show real personal data

# 📏 BR-F10-06 Screenshots never show real personal data

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A mock-up, a screenshot or a drawn page never shows real personal data: mock-ups use fictional data only, and captures of a running application use test accounts and test data only, refusing to start with an account marked as real.

## 💭 Why

Screenshots are committed, shared and published with the documentation. Real names, e-mail addresses, phone numbers or customer records in a picture are a privacy breach that git history keeps for ever. Refusing at the start is cheaper than finding it in a review ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md), [REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A mock-up shows `alex@example.test` | Passes: a reserved domain |
| A mock-up shows `jane.doe@acme-corp.com` | Fails: an address on a real domain (Proposed rule: only reserved domains `example.com`, `example.org`, `example.net`, `.test`, `.invalid`) |
| A capture account is declared `kind: test` | Accepted |
| A capture account is declared `kind: real`, or has no kind | The run refuses to start and names the account |
| A captured page holds an e-mail address on a real domain | The capture stops before saving, names the page and the text, and keeps no image of it |
| The run's output files | Hold no password or token: credentials come from the keyring or the environment |

## 📍 Applies to

[UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md).

## 🚧 Exceptions

None. The scan of the visible text is a safety net, not a proof: it finds the patterns it knows (e-mail addresses, phone numbers, card numbers), and the accounts and data the project declares as test ones remain the project's responsibility (Proposed).

## 🎛️ Configurable

A project may add patterns the scan refuses, and may list its own reserved test domains, in `gui.privacy` (Proposed). It cannot allow real data.

## ❓ Open questions

None.

---

⬅️ [BR-F10-05 Reverse-engineered screens stay "(Proposed)" until confirmed](br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md) · ⬆️ [Up](README.md)
