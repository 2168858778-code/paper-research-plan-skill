"""Verification: is the question falsifiable, the spine aligned, the plan feasible, the risks real?

  立得住  gap          known/unknown/to_verify are all present, each question points at a
                       `to_verify` gap, and each carries a judgement criterion
  对得上  alignment    every question owns one objective, one route (with inputs, outputs and
                       a verification) and one outcome; no orphan anywhere
  排得开  schedule     a dependency DAG with no cycle, predecessors finishing before their
                       successors start, every route covered, everything inside the period,
                       and only resources the plan actually has
  说得清  clarity      every risk has a trigger, a fallback and a decision month inside the
                       period, and every key claim is traceable to a reference or own data
"""

from __future__ import annotations

import copy
from typing import Any

from . import model as M


def _cycle(edges: dict[str, list[str]]) -> list[str] | None:
    state: dict[str, int] = {}

    def visit(n: str) -> list[str] | None:
        if state.get(n) == 1:
            return [n]
        if state.get(n) == 2:
            return None
        state[n] = 1
        for m in edges.get(n, []):
            got = visit(m)
            if got:
                return [n] + got
        state[n] = 2
        return None

    for n in list(edges):
        got = visit(n)
        if got:
            return got
    return None


def run(p: dict[str, Any]) -> dict[str, Any]:
    problems: dict[str, list[str]] = {k: [] for k in
                                      ("gap", "alignment", "schedule", "clarity")}
    Q = {q["id"]: q for q in p.get("questions") or []}
    O = {o["id"]: o for o in p.get("objectives") or []}
    R = {r["id"]: r for r in p.get("routes") or []}
    X = {x["id"]: x for x in p.get("outcomes") or []}
    refs = M.ids(p, "references")
    duration = (p.get("meta") or {}).get("duration_months")
    resources = (p.get("meta") or {}).get("resources") or {}
    available = set(map(str, (resources.get("data") or []) + (resources.get("equipment") or [])))

    # ---- 立得住 ---------------------------------------------------------- #
    gap = p.get("gap") or {}
    for k in ("known", "unknown", "to_verify"):
        if not gap.get(k):
            problems["gap"].append(
                f"gap.{k} is empty -- the brief asks for 已知 / 未知 / 待验证")
    if not Q:
        problems["gap"].append("no research question at all")
    to_verify = set(gap.get("to_verify") or [])
    for q in p.get("questions") or []:
        if len(q["text"]) < 12:
            problems["gap"].append(f"{q['id']}: the question is too short to be specific")
        if q["kind"] not in M.QUESTION_KINDS:
            problems["gap"].append(f"{q['id']}: unknown question kind {q['kind']!r}")
        if len(q["criterion"]) < M.MIN_CRITERION:
            problems["gap"].append(
                f"{q['id']}: no judgement criterion (how would we know the answer?)")
        if q["gap"] and q["gap"] not in to_verify:
            problems["gap"].append(
                f"{q['id']}: gap {q['gap']!r} is not one of the 待验证 items")
        if not q["gap"]:
            problems["gap"].append(f"{q['id']}: does not point at any 待验证 gap")

    # ---- 对得上 ---------------------------------------------------------- #
    obj_by_q: dict[str, list[str]] = {}
    for o in p.get("objectives") or []:
        obj_by_q.setdefault(o["question"], []).append(o["id"])
        if o["question"] not in Q:
            problems["alignment"].append(f"{o['id']}: question {o['question']!r} does not exist")
        if not o["text"]:
            problems["alignment"].append(f"{o['id']}: no objective text")
        ind = o["indicator"] or {}
        if not ind.get("metric") or ind.get("target") in (None, "") or not ind.get("unit"):
            problems["alignment"].append(
                f"{o['id']}: the indicator needs a metric, a target and a unit")
        if o["route"] not in R:
            problems["alignment"].append(f"{o['id']}: route {o['route']!r} does not exist")
        if o["outcome"] not in X:
            problems["alignment"].append(f"{o['id']}: outcome {o['outcome']!r} does not exist")
    for q in p.get("questions") or []:
        n = len(obj_by_q.get(q["id"], []))
        if n != 1:
            problems["alignment"].append(
                f"{q['id']}: {n} objective(s) attached, expected exactly 1")
    used_routes = {o["route"] for o in p.get("objectives") or []}
    used_outcomes = {o["outcome"] for o in p.get("objectives") or []}
    for orphan in sorted(set(R) - used_routes):
        problems["alignment"].append(f"{orphan}: route (orphan) is not attached to an objective")
    for orphan in sorted(set(X) - used_outcomes):
        problems["alignment"].append(f"{orphan}: outcome (orphan) is not attached to an objective")
    for r in p.get("routes") or []:
        if r["question"] not in Q:
            problems["alignment"].append(f"{r['id']}: question {r['question']!r} does not exist")
        if len(r["steps"]) < 2:
            problems["alignment"].append(
                f"{r['id']}: fewer than two steps -- that is a method name, not a route")
        for i, s in enumerate(r["steps"], 1):
            for k in ("action", "input", "output"):
                if len(s.get(k) or "") < M.MIN_STEP:
                    problems["alignment"].append(
                        f"{r['id']} step {i}: no {k} (a route step needs action, input, output)")
        v = r["verification"] or {}
        q = Q.get(r["question"])
        if v.get("method") not in M.METHOD_KINDS:
            problems["alignment"].append(
                f"{r['id']}: verification method {v.get('method')!r} is not one of "
                f"{M.METHOD_KINDS}")
        elif q and q["kind"] in M.COMPATIBLE and v["method"] not in M.COMPATIBLE[q["kind"]]:
            problems["alignment"].append(
                f"{r['id']}: a {q['kind']} question cannot be settled by "
                f"{v['method']} (compatible: {M.COMPATIBLE[q['kind']]})")
        for k in ("data", "baseline"):
            if len(v.get(k) or "") < M.MIN_STEP:
                problems["alignment"].append(f"{r['id']}: verification has no {k}")
    for x in p.get("outcomes") or []:
        if x["type"] not in M.OUTCOME_TYPES:
            problems["alignment"].append(f"{x['id']}: outcome type {x['type']!r} is not allowed")
        if len(x["criterion"]) < M.MIN_CRITERION:
            problems["alignment"].append(
                f"{x['id']}: no acceptance criterion for the outcome")

    # ---- 排得开 ---------------------------------------------------------- #
    tasks = p.get("schedule") or []
    if not tasks:
        problems["schedule"].append("no schedule at all")
    by_id = {t["id"]: t for t in tasks}
    edges: dict[str, list[str]] = {}
    for t in tasks:
        edges[t["id"]] = [d for d in t["depends_on"]]
        if not isinstance(t.get("start"), int) or not isinstance(t.get("end"), int):
            problems["schedule"].append(f"{t['id']}: start and end must be integer months")
            continue
        if t["end"] < t["start"]:
            problems["schedule"].append(f"{t['id']}: ends before it starts")
        if isinstance(duration, int) and t["end"] > duration:
            problems["schedule"].append(
                f"{t['id']}: ends at month {t['end']}, after the {duration}-month period")
        if not t["milestone"]:
            problems["schedule"].append(f"{t['id']}: no milestone")
        if t["route"] and t["route"] not in R:
            problems["schedule"].append(f"{t['id']}: route {t['route']!r} does not exist")
        for d in t["depends_on"]:
            if d not in by_id:
                problems["schedule"].append(f"{t['id']}: dependency {d!r} does not exist")
                continue
            dep = by_id[d]
            if isinstance(dep.get("end"), int) and isinstance(t.get("start"), int) \
                    and dep["end"] > t["start"]:
                problems["schedule"].append(
                    f"{t['id']}: starts at month {t['start']} but {d} finishes at "
                    f"{dep['end']}")
        for res in t["resources"]:
            if res not in available and res not in resources.get("personnel", []):
                problems["schedule"].append(
                    f"{t['id']}: uses {res!r}, which the plan does not list as a resource")
    cyc = _cycle(edges)
    if cyc:
        problems["schedule"].append("dependency cycle: " + " → ".join(cyc))
    covered = {t["route"] for t in tasks if t["route"]}
    # an outcome has to be delivered by a scheduled task, otherwise the last step of the
    # plan (the write-up) can quietly disappear and nothing notices
    produced = {t.get("produces") for t in tasks if t.get("produces")}
    for x in p.get("outcomes") or []:
        if x["id"] not in produced:
            problems["schedule"].append(
                f"{x['id']}: no scheduled task produces this outcome")
    for r in sorted(set(R) - covered):
        problems["schedule"].append(f"{r}: no scheduled task -- the route is only on paper")
    if not (resources.get("data") or []):
        problems["schedule"].append("no data resource is declared, so the plan's inputs are unmet")

    # ---- 说得清 ---------------------------------------------------------- #
    for rk in p.get("risks") or []:
        if rk["category"] not in M.RISK_CATEGORIES:
            problems["clarity"].append(
                f"{rk['id']}: category {rk['category']!r} is not one of "
                f"{M.RISK_CATEGORIES}")
        if len(rk["trigger"]) < M.MIN_TRIGGER:
            problems["clarity"].append(f"{rk['id']}: no trigger signal")
        if len(rk["fallback"]) < M.MIN_FALLBACK:
            problems["clarity"].append(f"{rk['id']}: no fallback plan")
        if not isinstance(rk.get("decide_by"), int):
            problems["clarity"].append(f"{rk['id']}: no decision month")
        elif isinstance(duration, int) and rk["decide_by"] > duration:
            problems["clarity"].append(
                f"{rk['id']}: the decision point is after the {duration}-month period")
    if not (p.get("risks") or []):
        problems["clarity"].append("no risk register at all")
    if not refs:
        problems["clarity"].append("no references: the key claims cannot be traced")
    for r in p.get("references") or []:
        if not r["citation"]:
            problems["clarity"].append(f"{r['id']}: reference has no citation string")
    for o in p.get("objectives") or []:
        if not refs and not (resources.get("data") or []):
            problems["clarity"].append(
                f"{o['id']}: neither a reference nor own data backs this objective")

    problems = {k: list(dict.fromkeys(v)) for k, v in problems.items()}
    summary = {
        "title": (p.get("meta") or {}).get("title"),
        "duration_months": duration,
        "gap": {k: len((p.get("gap") or {}).get(k) or []) for k in
                ("known", "unknown", "to_verify")},
        "questions": len(Q), "objectives": len(O), "routes": len(R), "outcomes": len(X),
        "questions_with_criterion": sum(1 for q in Q.values()
                                        if len(q["criterion"]) >= M.MIN_CRITERION),
        "routes_with_verification": sum(1 for r in R.values()
                                        if r["verification"].get("method")),
        "outcomes_with_criterion": sum(1 for x in X.values()
                                       if len(x["criterion"]) >= M.MIN_CRITERION),
        "tasks": len(tasks),
        "routes_scheduled": len(covered),
        "parallel_tasks": sum(1 for t in tasks if not t["depends_on"]),
        "risks": len(p.get("risks") or []),
        "risks_complete": sum(1 for r in p.get("risks") or []
                              if len(r["trigger"]) >= M.MIN_TRIGGER
                              and len(r["fallback"]) >= M.MIN_FALLBACK
                              and isinstance(r.get("decide_by"), int)),
        "references": len(refs),
        "problems": {k: len(v) for k, v in problems.items()},
    }
    summary["overall"] = _overall(summary)
    return {"schema": "plan-qa/1.0", "summary": summary, "problems": problems,
            "human_review": _checklist(problems)}


def _overall(s: dict) -> str:
    p = s["problems"]
    if p["gap"]:
        return "gap_not_specific"
    if p["alignment"]:
        return "mismatch"
    if p["schedule"]:
        return "schedule_broken"
    if p["clarity"]:
        return "risk_incomplete"
    return "pass"


def _checklist(problems: dict[str, list[str]]) -> list[dict]:
    action = {
        "gap": "state 已知 / 未知 / 待验证 and point each question at one 待验证 item with a "
               "criterion for judging the answer",
        "alignment": "give each question one objective, one route with action/input/output "
                     "per step, one verification and one outcome with a criterion",
        "schedule": "make the dependency graph acyclic, end predecessors before successors "
                    "start, cover every route, and only use declared resources",
        "clarity": "give every risk a trigger, a fallback and a decision month inside the "
                   "period; cite the references",
    }
    out = []
    for kind, items in problems.items():
        for it in items[:30]:
            out.append({"where": it.split(":")[0], "reason": it, "action": action[kind]})
    return out


# --------------------------------------------------------------------------- #
# self-test
# --------------------------------------------------------------------------- #

def _good() -> dict:
    return M.normalise({
        "meta": {"title": "two-point correction for drifting cantilevers",
                 "degree": "MSc", "duration_months": 24,
                 "resources": {"data": ["ramp log 2026"], "equipment": ["ramp oven"],
                               "personnel": ["supervisor", "student"]}},
        "gap": {"known": ["a single-point calibration removes offset at one temperature"],
                "unknown": ["how the coefficient varies between devices"],
                "to_verify": ["whether two-point correction holds across 280-340 K"]},
        "questions": [{"id": "q1",
                       "text": "does two-point correction keep the residual below 4 mV "
                               "across 280-340 K in three devices",
                       "kind": "causal", "criterion": "residual below 4 mV in all three "
                                                      "devices over ten ramps",
                       "gap": "whether two-point correction holds across 280-340 K"}],
        "objectives": [{"id": "o1", "question": "q1",
                        "text": "characterise the residual after two-point correction",
                        "indicator": {"metric": "residual", "target": 4, "unit": "mV"},
                        "route": "rt1", "outcome": "out1"}],
        "routes": [{"id": "rt1", "question": "q1",
                    "steps": [{"action": "mount three cantilevers in the oven",
                               "input": "three C-200 devices", "output": "mounted array"},
                              {"action": "ramp 280-340 K at 0.5 K/min and log",
                               "input": "mounted array", "output": "ramp log"},
                              {"action": "fit a two-point model and compute residuals",
                               "input": "ramp log", "output": "residual table"}],
                    "verification": {"method": "experiment",
                                     "data": "ten ramps on three devices",
                                     "baseline": "single-point calibration at 298 K"}}],
        "outcomes": [{"id": "out1", "type": "paper",
                      "text": "a methods paper on two-point correction",
                      "criterion": "residual below 4 mV reported for all three devices"}],
        "schedule": [{"id": "t1", "task": "build and calibrate the rig", "route": "rt1",
                      "start": 1, "end": 4, "depends_on": [],
                      "milestone": "rig calibrated", "resources": ["ramp oven"]},
                     {"id": "t2", "task": "run ten ramps", "route": "rt1",
                      "start": 5, "end": 12, "depends_on": ["t1"],
                      "milestone": "ramp log complete", "resources": ["ramp oven"]},
                     {"id": "t3", "task": "fit and write up", "route": "rt1",
                      "start": 13, "end": 20, "depends_on": ["t2"],
                      "milestone": "manuscript draft", "produces": "out1",
                      "resources": []}],
        "risks": [{"id": "rk1", "category": "data",
                   "text": "the ramp log may be too short",
                   "trigger": "fewer than six usable ramps by month 10",
                   "fallback": "extend the ramp campaign by four months using the spare oven",
                   "decide_by": 10},
                  {"id": "rk2", "category": "method",
                   "text": "the first-order fit may not converge",
                   "trigger": "residual above 10 mV after three fit attempts",
                   "fallback": "switch to a second-order model and report both",
                   "decide_by": 14}],
        "references": [{"id": "ref1",
                        "citation": "Li et al. 2020, J. Fab. Metrol. 12:45"}],
    })


def selftest() -> list[dict]:
    base = run(_good())
    out = [{"fault": "none", "expected": "pass", "got": base["summary"]["overall"],
            "ok": base["summary"]["overall"] == "pass"}]

    def mutate(fn):
        p = copy.deepcopy(_good())
        fn(p)
        return run(M.normalise(p))

    cases = [
        ("empty_to_verify", lambda p: p["gap"].update({"to_verify": []}),
         "gap_not_specific"),
        ("question_without_gap", lambda p: p["questions"][0].update({"gap": ""}),
         "gap_not_specific"),
        ("no_criterion", lambda p: p["questions"][0].update({"criterion": ""}),
         "gap_not_specific"),
        ("method_question_mismatch", lambda p: p["routes"][0]["verification"].update(
            {"method": "survey"}), "mismatch"),
        ("orphan_outcome", lambda p: p["outcomes"].append(
            {"id": "out2", "type": "dataset", "text": "an extra dataset",
             "criterion": "released with documentation and a data dictionary"}),
         "mismatch"),
        ("unverifiable_indicator", lambda p: p["objectives"][0].update(
            {"indicator": {"metric": "", "target": None, "unit": ""}}), "mismatch"),
        ("route_without_input", lambda p: p["routes"][0]["steps"][0].update(
            {"input": ""}), "mismatch"),
        ("dependency_cycle", lambda p: p["schedule"][0].update({"depends_on": ["t3"]}),
         "schedule_broken"),
        ("predecessor_after_start", lambda p: p["schedule"][1].update({"start": 2}),
         "schedule_broken"),
        ("over_the_period", lambda p: p["schedule"][2].update({"end": 30}),
         "schedule_broken"),
        ("route_unscheduled", lambda p: p["schedule"].pop(2), "schedule_broken"),
        ("unknown_resource", lambda p: p["schedule"][0].update(
            {"resources": ["clean room"]}), "schedule_broken"),
        ("risk_without_trigger", lambda p: p["risks"][0].update({"trigger": ""}),
         "risk_incomplete"),
        ("risk_decision_too_late", lambda p: p["risks"][0].update({"decide_by": 30}),
         "risk_incomplete"),
        ("no_references", lambda p: p.update({"references": []}), "risk_incomplete"),
    ]
    for name, fn, expect in cases:
        try:
            got = mutate(fn)["summary"]["overall"]
        except Exception as exc:                          # noqa: BLE001
            got = f"crash:{type(exc).__name__}"
        out.append({"fault": name, "expected": expect, "got": got, "ok": got == expect})
    return out
