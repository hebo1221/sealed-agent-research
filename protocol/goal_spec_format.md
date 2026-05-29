# `GOAL_SPEC.md` format

The `GOAL_SPEC.md` is the human-readable companion to a sealed preregistration
JSON. It exists because:

- Agents (and humans) read prose more reliably than JSON for understanding
  intent and rationale.
- The JSON is authoritative for machine-checkable constraints, but the
  rationale and the "why" benefit from natural language.
- A reviewer skimming the project structure should be able to read a single
  `GOAL_SPEC.md` and understand what is being attempted, without parsing JSON.

The relationship between the two files:

| `preregistration.<name>.json`              | `GOAL_SPEC.<name>.md`              |
| ------------------------------------------ | ---------------------------------- |
| machine-checkable                          | human-readable                     |
| authoritative for thresholds, formulas     | authoritative for rationale, "why" |
| validated against `preregistration.schema` | freeform markdown                  |
| SHA registered into `STATUS.json`          | SHA registered into `STATUS.json`  |

When the JSON and the markdown disagree on a numeric or structural fact, the
JSON wins. The markdown should describe the JSON in prose, not contradict it.

## Required sections

A `GOAL_SPEC.<name>.md` should contain:

1. **Why this `GOAL_SPEC` exists** — one paragraph of motivation.
2. **Thesis** — exact restatement of the JSON's `thesis` field.
3. **What is sealed / not sealed** — explicit list.
4. **Phases** — one section per phase with goal, method, acceptance, budget, deliverable.
5. **Stop conditions** — restated in prose.
6. **Forbidden actions** — restated in prose, with rationale for each.
7. **Architecture** — operational layout (which machines do what work).
8. **Honest uncertainty** — what the project explicitly may not be able to answer.

A `GOAL_SPEC.<name>.md` for a *supplement* preregistration (a v2, v3, etc.)
should additionally:

- Cite which earlier `GOAL_SPEC` files it inherits from.
- State explicitly what it adds beyond the inherited content.
- Include a "What is sealed unchanged from v_{n-1}" section.

See `examples/v4_moe_spike/GOAL_SPEC.v2.md` and `GOAL_SPEC.v3.md` for working
examples of the supplement pattern.

## Style guidance

- Write in the past or imperative as appropriate. Do not write speculation about
  outcomes (the prereg is sealed before execution; outcomes belong in `outcomes/`).
- Restate constraints; do not summarize them. Brevity for the reader is less
  important than legibility.
- Cite related work briefly in the motivation section. Heavy citation lists
  belong in the methodology paper, not the GOAL_SPEC.
- Use the second person ("you, the agent, should ...") sparingly. Most
  statements should be in the third person describing the protocol.
