# How it works, and why each rule is what it is

## 1. The gap is a triple, not a review

The brief names "已知 — 未知 — 待验证". Making that three lists means a plan whose background is
a field survey has an empty `to_verify` and is reported. Each question must then name one
`to_verify` item verbatim, which is what turns "背景材料真的指向这个缺口" into a lookup.

## 2. Falsifiability, approximated honestly

The tool cannot decide whether a question is scientific, but it can demand the two things a
falsifiable question always has: a `kind` (so the method can be checked against it) and a
`criterion` of at least twenty characters — the sentence that says how you would know the
answer. A question without a criterion is reported as `gap_not_specific`.

## 3. The five rings

`questions → objectives → routes → verification → outcomes` are joined by ids, so "各写各的"
becomes a broken link: every question must own exactly one objective, every objective exactly
one route and one outcome, and orphan routes and outcomes are reported. Two shape rules carry
the weight:

* **a route step must declare action, input and output** — that is the difference between a
  technical route and a list of method names;
* **the verification method must be compatible with the question kind** — a `causal` question
  cannot be settled by a `survey`. The compatibility table is in `plankit/model.py` and is
  meant to be edited for a different field.

## 4. The schedule is a graph

Four checks, all mechanical:

* **acyclic** — a depth-first search over `depends_on`;
* **predecessors finish before successors start** — `dep.end <= task.start`;
* **inside the period** — every `end ≤ duration_months`;
* **only declared resources** — a task may use a resource listed in `meta.resources`.

Plus coverage: every route has a scheduled task, and — the rule that came from a failure —
**every outcome is produced by some task** (`produces`).

## 5. Risks need a decision point

A trigger that is at least eight characters, a fallback of at least ten, a category from
{data, method, schedule, ethics}, and a decision month inside the period. A risk without a
decision point is a wish; a decision point after the project ends is not a decision.

## 6. Rules set by a failure

1. **Removing the write-up task was not detected.** The route was still "covered" by its
   earlier tasks, so deleting the task that produces the paper left the plan passing. The
   `produces` field and its rule were added: an outcome must be delivered by a task, and the
   `outcome_not_produced` case now fails as it should.
2. **The schedule renderer did not show `produces`**, so the new link was invisible in the
   table a human reads. It is now a column.

## 7. What is not measured, on purpose

Whether the question is worth asking, whether the method will work, whether the fallback is
realistic. The tool proves the gap is stated as a gap, the spine is aligned, the schedule is
a feasible acyclic plan that fits the period and the resources, and every risk has a trigger
and a way out. Judgement about the science stays with the supervisor and the committee — and
`PLAN.md` is laid out so their reading takes minutes.
