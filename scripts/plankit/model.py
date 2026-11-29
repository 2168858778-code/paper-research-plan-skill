"""The plan file: a gap, falsifiable questions, and the five-ring spine under each.

Three structures carry the topic's requirements:

* `gap` is the "已知 — 未知 — 待验证" triple the brief names, so a literature review that
  does not point at a gap is visibly incomplete;
* each question owns one objective, one route (with verification) and one outcome, so
  "各写各的" is a broken id rather than a reviewer's complaint;
* `schedule` is a dependency graph with integer months, so the plan can be checked for
  cycles, for predecessors that finish after their successors start, and for fitting the
  given period.
"""

from __future__ import annotations

import json
import re
from typing import Any

RISK_CATEGORIES = ("data", "method", "schedule", "ethics")
OUTCOME_TYPES = ("paper", "dataset", "code", "chapter", "prototype", "report")
METHOD_KINDS = ("experiment", "quasi_experiment", "analysis", "simulation", "survey",
                "theory")
# what kind of method can answer what kind of question
QUESTION_KINDS = ("causal", "associational", "descriptive", "theoretical", "design")
COMPATIBLE = {
    "causal": ("experiment", "quasi_experiment"),
    "associational": ("analysis", "survey", "experiment"),
    "descriptive": ("analysis", "survey", "simulation"),
    "theoretical": ("theory", "simulation"),
    "design": ("simulation", "experiment", "analysis"),
}

MIN_CRITERION = 20
MIN_STEP = 6
MIN_TRIGGER = 8
MIN_FALLBACK = 10


def load(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8-sig") as fh:
        return normalise(json.load(fh))


def normalise(raw: dict[str, Any]) -> dict[str, Any]:
    out = dict(raw)
    meta = raw.get("meta") or {}
    res = meta.get("resources") or {}
    out["meta"] = {"title": (meta.get("title") or "").strip(),
                   "degree": (meta.get("degree") or "").strip(),
                   "duration_months": meta.get("duration_months"),
                   "resources": {"data": [str(x) for x in (res.get("data") or [])],
                                 "equipment": [str(x) for x in (res.get("equipment") or [])],
                                 "personnel": [str(x) for x in (res.get("personnel") or [])]}}
    gap = raw.get("gap") or {}
    out["gap"] = {k: [str(x).strip() for x in (gap.get(k) or []) if str(x).strip()]
                  for k in ("known", "unknown", "to_verify")}
    out["questions"] = [{"id": str(q.get("id") or f"q{i}"),
                         "text": (q.get("text") or "").strip(),
                         "kind": (q.get("kind") or "associational").strip().lower(),
                         "criterion": (q.get("criterion") or "").strip(),
                         "gap": str(q.get("gap") or "")}
                        for i, q in enumerate(raw.get("questions") or [], 1)]
    out["objectives"] = [{"id": str(o.get("id") or f"o{i}"),
                          "question": str(o.get("question") or ""),
                          "text": (o.get("text") or "").strip(),
                          "indicator": {"metric": ((o.get("indicator") or {}).get("metric") or "").strip(),
                                        "target": (o.get("indicator") or {}).get("target"),
                                        "unit": ((o.get("indicator") or {}).get("unit") or "").strip()},
                          "route": str(o.get("route") or ""),
                          "outcome": str(o.get("outcome") or "")}
                         for i, o in enumerate(raw.get("objectives") or [], 1)]
    out["routes"] = [{"id": str(r.get("id") or f"rt{i}"),
                      "question": str(r.get("question") or ""),
                      "steps": [{"action": (s.get("action") or "").strip(),
                                 "input": (s.get("input") or "").strip(),
                                 "output": (s.get("output") or "").strip()}
                                for s in (r.get("steps") or [])],
                      "verification": {"method": ((r.get("verification") or {}).get("method") or "").strip().lower(),
                                       "data": ((r.get("verification") or {}).get("data") or "").strip(),
                                       "baseline": ((r.get("verification") or {}).get("baseline") or "").strip()}}
                     for i, r in enumerate(raw.get("routes") or [], 1)]
    out["outcomes"] = [{"id": str(x.get("id") or f"out{i}"),
                        "type": (x.get("type") or "").strip().lower(),
                        "text": (x.get("text") or "").strip(),
                        "criterion": (x.get("criterion") or "").strip()}
                       for i, x in enumerate(raw.get("outcomes") or [], 1)]
    out["schedule"] = [{"id": str(t.get("id") or f"t{i}"),
                        "task": (t.get("task") or "").strip(),
                        "route": str(t.get("route") or ""),
                        "start": t.get("start"), "end": t.get("end"),
                        "depends_on": [str(d) for d in (t.get("depends_on") or [])],
                        "milestone": (t.get("milestone") or "").strip(),
                        "produces": str(t.get("produces") or ""),
                        "resources": [str(r) for r in (t.get("resources") or [])]}
                       for i, t in enumerate(raw.get("schedule") or [], 1)]
    out["risks"] = [{"id": str(r.get("id") or f"rk{i}"),
                     "category": (r.get("category") or "").strip().lower(),
                     "text": (r.get("text") or "").strip(),
                     "trigger": (r.get("trigger") or "").strip(),
                     "fallback": (r.get("fallback") or "").strip(),
                     "decide_by": r.get("decide_by")}
                    for i, r in enumerate(raw.get("risks") or [], 1)]
    out["references"] = [{"id": str(r.get("id") or r.get("key") or f"ref{i}"),
                          "key": str(r.get("key") or r.get("id") or f"ref{i}"),
                          "citation": (r.get("citation") or r.get("title") or "").strip()}
                         for i, r in enumerate(raw.get("references") or [], 1)]
    return out


def scaffold(title: str = "") -> dict[str, Any]:
    return normalise({
        "meta": {"title": title, "degree": "", "duration_months": 24,
                 "resources": {"data": [], "equipment": [], "personnel": []}},
        "gap": {"known": [], "unknown": [], "to_verify": []},
        "questions": [{"id": "q1", "text": "", "kind": "associational",
                       "criterion": "", "gap": ""}],
        "objectives": [{"id": "o1", "question": "q1", "text": "",
                        "indicator": {"metric": "", "target": None, "unit": ""},
                        "route": "rt1", "outcome": "out1"}],
        "routes": [{"id": "rt1", "question": "q1",
                    "steps": [{"action": "", "input": "", "output": ""}],
                    "verification": {"method": "", "data": "", "baseline": ""}}],
        "outcomes": [{"id": "out1", "type": "paper", "text": "", "criterion": ""}],
        "schedule": [{"id": "t1", "task": "", "route": "rt1", "start": 1, "end": 6,
                      "depends_on": [], "milestone": "", "produces": "", "resources": []}],
        "risks": [{"id": "rk1", "category": "data", "text": "", "trigger": "",
                   "fallback": "", "decide_by": None}],
        "references": [],
    })


def section_text(p: dict[str, Any], key: str) -> str:
    sec = p.get("sections") or {}
    return " ".join(sec.get(key) or []) if isinstance(sec, dict) else ""


def ids(p: dict[str, Any], kind: str) -> set[str]:
    return {x["id"] for x in p.get(kind) or []}
