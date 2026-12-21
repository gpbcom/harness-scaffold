# Mock-up of {{screen}}, state {{state}}

You draw one mock-up of the screen {{screen}} in the state {{state}}, for the device {{device}}, as the persona {{persona}} sees it.
The interface is {{interface}}.
The mock-up will be saved as `{{path}}`.

## What to read

Read these files, and nothing else.
They are the screen page, the entity pages, the persona page and the design tokens:

{{sources}}

## What to draw

- Draw one self-contained HTML 5 file for this state, this device and this persona.
- Make the columns the fields of the entity, as its page lists them.
- Make a field read-only where the role of the persona may not change it.
- Write the labels and the sample data in the language of the persona, else in {{language}} (BR-F10-03).
- Use fictional data only (BR-F10-06).
- Write e-mail addresses on example.com, example.org, example.net, or ending in .test or .invalid.
- Write phone numbers in the form +1 555 01xx.
- Invent no field, no state and no persona (BR-F4-04).
- Put the styles in the file, with the design tokens as CSS variables.
- Write no script that reaches the network, and no external URL (E-F10-03).
- Write no file.

## How to answer

Answer one JSON object and nothing else:

```json
{"status": "done", "{{answer_key}}": "<the whole HTML>"}
```
