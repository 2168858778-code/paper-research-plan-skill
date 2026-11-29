# Troubleshooting: symptom → cause → action

## Setup

**`check` says `no plan.json`** — run `plan.py init -o work/ --title "..." --months 24`
(or `run_case.py prepare`), then fill the arrays.

**`init` produced a one-question skeleton** — every ring is already linked: `q1` → `o1` →
`rt1` → `out1`. When you add a question, add its four siblings in the same edit or the
count check will fire.

## The verdict

**`gap_not_specific`**
* `gap.to_verify is empty` → the plan has no 待验证 item; the background is a survey, not a gap.
* `q1: does not point at any 待验证 gap` → set `gap` to one of the `to_verify` strings.
* `q1: gap '...' is not one of the 待验证 items` → the match is verbatim; copy the string.
* `q1: no judgement criterion (how would we know the answer?)` → write how you would judge
  the answer, at least twenty characters.
* `q1: the question is too short to be specific` / `unknown question kind` → fix the text or
  the `kind`.

**`mismatch`**
* `q1: 2 objective(s) attached, expected exactly 1` → split or merge the objectives.
* `out2: outcome (orphan) is not attached to an objective` → link it, or delete it.
* `rt1: a causal question cannot be settled by survey` → change the method
  (`experiment`/`quasi_experiment` for causal) or the question kind.
* `rt1 step 1: no input` → every step needs action, input and output.
* `o1: the indicator needs a metric, a target and a unit` → "improve performance" is not an
  indicator.
* `out1: no acceptance criterion for the outcome` → say what counts as delivered.

**`schedule_broken`**
* `dependency cycle: t1 → t3 → t1` → break the loop.
* `t2: starts at month 2 but t1 finishes at 4` → move the start, or the predecessor.
* `t3: ends at month 30, after the 24-month period` → shorten the task or extend the period.
* `t1: uses 'clean room', which the plan does not list as a resource` → declare it in
  `meta.resources`.
* `rt1: no scheduled task` → a route that is not scheduled is only on paper.
* `out1: no scheduled task produces this outcome` → the write-up has no slot; give the final
  task `produces: out1`.
* `no data resource is declared` → the plan has no inputs.

**`risk_incomplete`**
* `rk1: no trigger signal` → name the event that tells you the risk happened.
* `rk1: no fallback plan` → say what you do then.
* `rk1: no decision month` / `the decision point is after the period` → a decision you take
  after the project is not a decision.
* `no references` → the key claims cannot be traced.

## Rendering

**`SCHEDULE.md` has an empty bar chart** — every task has a non-integer month, or the period
is zero; both are reported in the verdict too.

**`PLAN.md` shows `**missing**`** — an objective points at a route or outcome id that does not
exist (the same finding as `mismatch`).

## Workflow

**`finish` says `verdict pass` but contract fields are empty** — `finish` fills the plan
metrics; the contract fields are yours: `run_case.py set plan_document=见 PLAN.md --cite q1`.

**`run_case.py check` fails while `plan.py check` passes** — `result.json` is stale; run
`finish` again, then `set`.

**I shortened the period and everything broke** — expected: tasks and risk decision points are
both bound by `duration_months`.

## Still stuck

1. `plan.py selftest` — if this fails, the environment is broken.
2. `matrix.tsv` — one row per question; a missing cell is visible at a glance.
3. `python3 -c "import json;q=json.load(open('plan-qa.json'));print(q['summary'])"`.
