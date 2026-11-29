#!/usr/bin/env python3
"""The fixture: one question, its objective/route/verification/outcome, a 3-task schedule.

The good plan lives in `plankit.verify_plan._good()` so the self-test and the example cannot
drift apart.

    python3 examples/make_demo.py --out DIR
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from plankit import model as M        # noqa: E402
from plankit import verify_plan as V  # noqa: E402


def good() -> dict:
    return M.normalise(V._good())


def damage(fn) -> dict:
    p = copy.deepcopy(V._good())
    fn(p)
    return M.normalise(p)


DAMAGE = {
    "empty_to_verify": (lambda p: p["gap"].update({"to_verify": []}), "gap_not_specific"),
    "question_without_gap": (
        lambda p: p["questions"][0].update({"gap": ""}), "gap_not_specific"),
    "no_criterion": (
        lambda p: p["questions"][0].update({"criterion": ""}), "gap_not_specific"),
    "method_question_mismatch": (
        lambda p: p["routes"][0]["verification"].update({"method": "survey"}), "mismatch"),
    "orphan_outcome": (
        lambda p: p["outcomes"].append(
            {"id": "out2", "type": "dataset", "text": "an extra dataset",
             "criterion": "released with documentation and a data dictionary"}), "mismatch"),
    "unverifiable_indicator": (
        lambda p: p["objectives"][0].update(
            {"indicator": {"metric": "", "target": None, "unit": ""}}), "mismatch"),
    "route_without_input": (
        lambda p: p["routes"][0]["steps"][0].update({"input": ""}), "mismatch"),
    "dependency_cycle": (
        lambda p: p["schedule"][0].update({"depends_on": ["t3"]}), "schedule_broken"),
    "predecessor_after_start": (
        lambda p: p["schedule"][1].update({"start": 2}), "schedule_broken"),
    "over_the_period": (
        lambda p: p["schedule"][2].update({"end": 30}), "schedule_broken"),
    "outcome_not_produced": (lambda p: p["schedule"].pop(2), "schedule_broken"),
    "unknown_resource": (
        lambda p: p["schedule"][0].update({"resources": ["clean room"]}), "schedule_broken"),
    "risk_without_trigger": (
        lambda p: p["risks"][0].update({"trigger": ""}), "risk_incomplete"),
    "risk_decision_too_late": (
        lambda p: p["risks"][0].update({"decide_by": 30}), "risk_incomplete"),
    "no_references": (lambda p: p.update({"references": []}), "risk_incomplete"),
}


def build(outdir: str) -> str:
    os.makedirs(outdir, exist_ok=True)
    p = os.path.join(outdir, "plan.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(good(), fh, ensure_ascii=False, indent=1)
    return p


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args()
    print(f"wrote {build(a.out)}")
    print(f"{len(DAMAGE)} damages available to run_example")
