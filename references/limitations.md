# Known limitations

Visible at run time: `plan-qa.json` (`problems`), `SCHEDULE.md`, `QA.md`,
`result.json` → `uncertainty`.

## What is not judged

| not judged | consequence |
|---|---|
| whether the question is scientifically worth asking | a well-formed but dull question passes |
| whether the criterion is really decisive | a twenty-character platitude counts as a criterion |
| whether the method will work | only that the method type is compatible with the question kind |
| whether the fallback is realistic | only that one is written |
| whether the workload per month is sane | only that the task intervals fit the period |

## The gap

* The `to_verify` match is a **verbatim string comparison**. Rewording a gap between the
  `gap.to_verify` list and a question is reported as "not one of the 待验证 items", even when
  it obviously is. Copy the string.
* An empty `known` list is reported, but a `known` list of vague statements is not.
* The three lists are not checked for consistency with each other (an item can appear in both
  `known` and `unknown`).

## Falsifiability

* It is approximated by a `criterion` of at least twenty characters and a `kind`. A criterion
  like "we will see whether it works" passes at that length.
* The question text only has a minimum length; nothing checks that it is a question.

## The five rings

* Compatibility between question kind and method is a small table in `plankit/model.py`; a
  legitimate cross-disciplinary design (a `theory` route for a `causal` question, for
  instance) is reported and the table has to be edited.
* A route step must have action, input and output of six characters, but nothing checks that
  the output of one step is the input of the next — the chain is described, not validated.
* An objective's indicator is checked for presence, not for reachability.

## The schedule

* Months are integers; day-level planning is out of scope.
* Resource **conflicts** are not detected: two parallel tasks may claim the same instrument.
* `produces` ties an outcome to a task, but nothing checks that the producing task ends after
  the data collection it depends on.
* An empty `depends_on` marks a task as parallel — the plan cannot express "starts after
  month 3 for an external reason" other than by its `start`.

## Risks

* Length thresholds (8 and 10 characters) are the only content checks.
* `category` is a four-value enum; a risk that is really "collaboration" has to be filed under
  `schedule`.
* A fallback that is written but empty in substance passes.

## Scale

* A dozen questions, sixty tasks and twenty risks run instantly; the cycle check is a DFS over
  the dependency graph.
