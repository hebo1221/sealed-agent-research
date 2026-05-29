# GOAL_SPEC — `<short project name>`

A natural-language complement to `preregistration.<name>.json`. The JSON is
authoritative for machine-checkable constraints (detectors, thresholds, search
axes); this Markdown is the human-readable companion that the agent reads at
the start of every session.

If the JSON and this file conflict, **the JSON wins**.

## 0. Why this `GOAL_SPEC` exists

<one paragraph explaining the project's motivation and the question being
answered. Cite related work briefly.>

## 1. Thesis

> <one-sentence falsifiable thesis. Identical to the `thesis` field in the JSON.>

## 2. What is sealed

The following are committed and may not be modified post-commit:

- Detector formulas and thresholds (`detectors` in the JSON)
- Search axes and their hard_max / hard_min (`search_axes`)
- Phase acceptance criteria (`phases.*.acceptance`)
- Stop conditions
- Forbidden actions list

What is **not** sealed:

- The agent's day-to-day execution choices within each phase
- Which configurations to test in what order (within sealed axes)
- Auxiliary measurements added for analysis only

## 3. Phases

### Phase `<phase_name>`

**Goal**: <what produces what>

**Method**: <how>

**Acceptance**:

- Pass: <concrete>
- Fail: <concrete>

**Budget**: <GPU-hours, wall-clock, configs>

**Deliverable**: `<path/to/output.json>`

(repeat for each phase)

## 4. Stop conditions

(restate the JSON's `stop_conditions` in prose)

## 5. Forbidden actions

(restate the JSON's `forbidden_actions` in prose, with rationale)

## 6. Architecture

How the work is executed:

- Compute: <which machines do what work>
- Files: <where preregs / status / reports live>
- Agent: <which AI agent orchestrates; what its access scope is>

## 7. Honest uncertainty

What this project explicitly may not be able to answer, given the design:

- <limitation 1>
- <limitation 2>

A null result under the declared search frontier is an honest finding, not
a failure of the search.
