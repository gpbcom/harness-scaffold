🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F10-05 Reverse-engineered screens stay "(Proposed)" until confirmed

# 📏 BR-F10-05 Reverse-engineered screens stay "(Proposed)" until confirmed

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A screen specification drawn from an existing application stays "(Proposed)" until a person confirms it: every statement carries the mark and cites the file or screenshot that shows it, and the tool never marks a drawn page as confirmed.

## 💭 Why

The code shows what the application does, not what it was meant to do. A drawn page that read as decided would turn a bug into a requirement. This is the rule of retro-specs for the whole tool ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)), applied to screens ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A drawn page says "The list has a status filter (Proposed). Source: `src/views/Customers.vue` line 41" | Passes |
| A drawn statement cites no file or screenshot | Fails the check, and the page is not written |
| A drawn page's status line | `🔄 drawn from the code`, never `✅ specified` |
| A person removes the mark of a statement after reading it | The statement is confirmed, and the check no longer lists it |
| An agent removes a mark | A reviewer fails it: only a person confirms |

## 📍 Applies to

[UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md).

## 🚧 Exceptions

None.

## 🎛️ Configurable

No. The marks are removed by a person, one statement or one page at a time, and a page with a mark left appears in the report of [S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) as waiting for confirmation.

## ❓ Open questions

None.

---

⬅️ [BR-F10-04 A screenshot is redrawn when a specification it comes from changes](br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md) · ⬆️ [Up](README.md) · ➡️ [BR-F10-06 Screenshots never show real personal data](br-f10-06-screenshots-never-show-real-personal-data.md)
