# plan.json — fields, rules and exports

## `meta{}`

| field | type | req | meaning |
|-|-|-|-|
| `title` | string | | the plan's title |
| `degree` | string | | `MSc`, `PhD`, … |
| `duration_months` | int | ✔ | every task and every risk decision point must end inside it |
| `resources.data[]` | string[] | ✔ (≥1) | the data sources the plan relies on |
| `resources.equipment[]` | string[] | | instruments |
| `resources.personnel[]` | string[] | | people or roles |

A task may only use a resource listed under `data`, `equipment` or `personnel`.

## `gap{}` — the 已知 / 未知 / 待验证 triple

| field | type | req | meaning |
|-|-|-|-|
| `known[]` | string[] | ✔ | what the field already establishes |
| `unknown[]` | string[] | ✔ | what is not known |
| `to_verify[]` | string[] | ✔ | what this plan will actually test |

Each `questions[].gap` must be one of the `to_verify` strings, verbatim.

## `questions[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `q1`, … |
| `text` | string | ✔ (≥12 chars) | the question |
| `kind` | string | ✔ | `causal` · `associational` · `descriptive` · `theoretical` · `design` |
| `criterion` | string | ✔ (≥20 chars) | how the answer would be judged — this is what makes it falsifiable |
| `gap` | string | ✔ | which `to_verify` item it addresses |

## `objectives[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `o1`, … |
| `question` | string | ✔ | the question it serves; exactly one objective per question |
| `text` | string | ✔ | the objective |
| `indicator` | object | ✔ | `{metric, target, unit}` — all three required |
| `route` | string | ✔ | the route that delivers it |
| `outcome` | string | ✔ | the outcome it produces |

## `routes[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `rt1`, … |
| `question` | string | ✔ | the question it answers |
| `steps[]` | array | ✔ (≥2) | each `{action, input, output}` (≥6 chars each) |
| `verification` | object | ✔ | `{method, data, baseline}` |

`method` must be one of `experiment` `quasi_experiment` `analysis` `simulation` `survey`
`theory`, and must be compatible with the question's kind:

| question kind | compatible methods |
|-|-|
| `causal` | experiment, quasi_experiment |
| `associational` | analysis, survey, experiment |
| `descriptive` | analysis, survey, simulation |
| `theoretical` | theory, simulation |
| `design` | simulation, experiment, analysis |

## `outcomes[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `out1`, … |
| `type` | string | ✔ | `paper` `dataset` `code` `chapter` `prototype` `report` |
| `text` | string | ✔ | the deliverable |
| `criterion` | string | ✔ (≥20 chars) | what counts as delivered |

## `schedule[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `t1`, … |
| `task` | string | ✔ | the task |
| `route` | string | | the route it advances; every route needs at least one task |
| `start`, `end` | int | ✔ | months, 1-based |
| `depends_on[]` | string[] | | predecessor task ids |
| `milestone` | string | ✔ | the checkpoint |
| `produces` | string | ✔ (one task per outcome) | the outcome id this task delivers |
| `resources[]` | string[] | | must be declared in `meta.resources` |

Rules: no cycle; a predecessor must finish at or before the successor's start; all months
within `duration_months`; every route scheduled; every outcome produced by some task.

## `risks[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `rk1`, … |
| `category` | string | ✔ | `data` · `method` · `schedule` · `ethics` |
| `text` | string | ✔ | the risk |
| `trigger` | string | ✔ (≥8 chars) | the signal that it has happened |
| `fallback` | string | ✔ (≥10 chars) | what you do then |
| `decide_by` | int | ✔ | the month by which the decision is taken, inside the period |

## `references[]`

| field | type | req |
|-|-|-|
| `id` | string | ✔ |
| `citation` | string | ✔ |

At least one reference is required, so the key claims are traceable.

## Checks and verdicts

| verdict | triggered by |
|-|-|-|
| `gap_not_specific` | an empty `known`/`unknown`/`to_verify`; no question; a question under 12 characters; an unknown kind; no criterion; a question that names no `to_verify` item or names one that does not exist |
| `mismatch` | question/objective counts differ; an orphan route or outcome; an objective pointing at a missing route/outcome; an indicator missing metric/target/unit; a route with fewer than two steps; a step missing action/input/output; an unknown verification method; a method incompatible with the question kind; a verification without data or baseline; an unknown outcome type; an outcome without a criterion |
| `schedule_broken` | no schedule; non-integer months; a task ending before it starts; a task past the period; no milestone; a missing route; a missing dependency; a dependency that finishes after the successor starts; a cycle; an undeclared resource; a route with no task; an outcome with no producing task; no declared data resource |
| `risk_incomplete` | an unknown risk category; no trigger; no fallback; no decision month; a decision month past the period; no risk register; no references; a reference without a citation |
| `pass` | none of the above |

## Exports

| file | content |
|-|-|
| `PLAN.md` | the 已知—未知—待验证 triple, then each question with its objective, indicator, verification, outcome and route steps |
| `matrix.tsv` | one row per question: kind, objective, indicator, route, verification method/data, outcome |
| `SCHEDULE.md` | a month-bar chart (`█` per active month) and the dependency table with `produces` and resources |
| `RISKS.md` | category, trigger, fallback and decision month per risk |
| `QA.md` / `plan-qa.json` | verdict, counts, the fix list |
