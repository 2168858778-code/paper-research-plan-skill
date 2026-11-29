# 开题报告与研究计划书 — a stated gap, an aligned spine, a feasible schedule

**Challenge:** `challenge-142d91a2` — 写作15｜开题报告与研究计划书
**Entry point:** [`SKILL.md`](SKILL.md)

A research plan whose gap is written as 已知 / 未知 / 待验证, whose every question owns one
objective, one route (with action/input/output per step), one verification and one outcome,
and whose schedule is a dependency graph that fits the period and the declared resources.

## Quick start

```bash
python3 scripts/plan.py init -o work/ --title "..." --months 24
#  ... fill work/plan.json ...
python3 scripts/plan.py check  work/
python3 scripts/plan.py export work/       # PLAN.md / matrix.tsv / SCHEDULE.md / RISKS.md

python3 examples/run_example.py            # fixture + 15 injected damages
```

Case directory:

```bash
python3 scripts/run_case.py prepare --input /input --output /app/output
python3 scripts/run_case.py finish  --output /app/output
python3 scripts/run_case.py set plan_document=见 PLAN.md --cite q1 --output /app/output
python3 scripts/run_case.py check   --output /app/output
```

## Layout

| path | what |
|-|-|
| `SKILL.md` | the contract: the four checks, the schema, limits |
| `scripts/plan.py` | CLI: `init`, `check`, `export`, `selftest` |
| `scripts/run_case.py` | case runner: `prepare`, `finish`, `set`, `check` |
| `scripts/plankit/model.py` | gap triple, questions, the five rings, schedule, risks; the compatibility table |
| `scripts/plankit/verify_plan.py` | gap, alignment, schedule (DAG + coverage), clarity |
| `scripts/plankit/render_plan.py` | PLAN / matrix.tsv / SCHEDULE (month bars) / RISKS / QA |
| `references/plan-schema.md` | every field, the compatibility table, the verdict mapping |
| `references/method.md` | why these rules, and the two set by a failure |
| `references/limitations.md` · `references/troubleshooting.md` | what is not judged · symptom → action |
| `examples/make_demo.py` | one question with its four rings, three tasks, two risks, 15 damages |
| `examples/run_example.py` | the regression gate |

## Measured, not asserted

| what | result |
|-|-|
| Fixture (gap triple 1/1/1, 1 question with a criterion, 1 objective/route/outcome, 3 tasks with a dependency chain, 2 complete risks, 1 reference) | **pass** |
| 15 injected damages (empty `to_verify`, question without a gap, no criterion, method incompatible with a causal question, orphan outcome, unmeasurable indicator, route step without input, dependency cycle, predecessor starting too late, task past the period, outcome with no producing task, undeclared resource, risk without a trigger, decision point past the period, no references) | **15/15 caught**, each with its intended verdict |
| `plan.py selftest` | **16/16** — 15 verdicts, a clean plan, the renderers |
| Exports | `PLAN.md` with 已知—未知—待验证 and the five rings, `matrix.tsv` header + 1 row, `SCHEDULE.md` with a `█` month bar and the dependency table, `RISKS.md` with triggers |

## The four questions

* **立得住 — gap.** The background is a **triple**: 已知 / 未知 / 待验证. Each question must
  name one `to_verify` item verbatim and carry a `criterion` — the sentence saying how the
  answer would be judged. A question without one is reported.
* **对得上 — alignment.** Five rings joined by ids: question → objective → route →
  verification → outcome. Every step declares action, input and output; the verification
  method must be **compatible with the question kind** (a causal question cannot be settled by
  a survey); every outcome carries an acceptance criterion.
* **排得开 — schedule.** A dependency graph: acyclic, predecessors finishing before
  successors start, everything inside `duration_months`, only declared resources, every route
  scheduled, and **every outcome produced by a task**.
* **说得清 — clarity.** Every risk carries a category, a trigger, a fallback and a decision
  month inside the period; the plan carries references so its key claims can be traced.

## Design decisions worth arguing about

1. **The gap is a triple.** "背景材料真的指向这个缺口" becomes checkable the moment the gap has
   a `to_verify` list to point at.
2. **Falsifiability is approximated by a criterion**, and the approximation is stated in the
   docs rather than dressed up.
3. **Method–question compatibility is a table, not a judgement.** It is small, editable, and
   wrong in the honest way — it says so in the module, and the limitation is documented.
4. **The schedule is a graph**, so cycles and impossible orderings are caught rather than
   discovered in month five.
5. **Every outcome needs a producing task.** This rule came from a failure: deleting the
   write-up task left the plan passing, because the route was still "covered" by its earlier
   tasks. The `produces` field closes that hole.
6. **The checker is tested against itself**, and the rule it got wrong during bring-up is
   recorded in `references/method.md` §6.

## Requirements

Python 3.9+, standard library only. No model, no network. Verified: Python 3.12.14,
Windows 11.

---

## Repository

Public: <https://github.com/2168858778-code/paper-research-plan-skill>

## Change log

* `1.0.0` — gap triple, falsifiability criteria, the five-ring spine with a method
  compatibility table, a dependency schedule with resources and outcomes, a risk register with
  decision points, five exports, a fixture with 15 damages, a 16-case self-test.
* fixes during bring-up: removing the final task of a route was undetected because the route
  stayed "covered" — `schedule[].produces` and the "every outcome has a producing task" rule
  were added, and the schedule table now shows the column.
