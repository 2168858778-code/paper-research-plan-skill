#!/usr/bin/env python3
"""End-to-end regression for the research-plan skill.

    python3 examples/run_example.py        # PASS/FAIL, exit 0/1
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLI = os.path.join(ROOT, "scripts", "plan.py")
sys.path.insert(0, HERE)


def run(args: list[str]) -> tuple[int, str]:
    r = subprocess.run([sys.executable, CLI] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def load(p):
    with open(p, encoding="utf-8-sig") as fh:
        return json.load(fh)


def dump(p, o):
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(o, fh, ensure_ascii=False, indent=1)


def main() -> int:
    import make_demo

    fails: list[str] = []

    def check(cond, msg):
        if not cond:
            fails.append(msg)

    tmp = tempfile.mkdtemp(prefix="plan-example-")
    out = os.path.join(tmp, "out")
    os.makedirs(out, exist_ok=True)
    dump(os.path.join(out, "plan.json"), make_demo.good())

    rc, o = run(["check", out])
    print(o.strip().splitlines()[0])
    qa = load(os.path.join(out, "plan-qa.json"))
    s = qa["summary"]
    check(rc == 0, "check failed on the good plan")
    check(s["overall"] == "pass", f"overall {s['overall']}")
    check(s["gap"]["known"] and s["gap"]["to_verify"], "the gap triple is incomplete")
    check(s["questions"] == s["objectives"] == 1, "question/objective counts off")
    check(s["questions_with_criterion"] == 1, "the question has no criterion")
    check(s["routes_scheduled"] == s["routes"] == 1, "the route is not scheduled")
    check(s["tasks"] == 3, f"{s['tasks']} tasks")
    check(s["risks_complete"] == s["risks"] == 2, "a risk is incomplete")

    rc, o = run(["export", out])
    for f in ("PLAN.md", "matrix.tsv", "SCHEDULE.md", "RISKS.md", "QA.md"):
        check(os.path.exists(os.path.join(out, f)), f"{f} missing")
    md = open(os.path.join(out, "PLAN.md"), encoding="utf-8").read()
    check("已知 — 未知 — 待验证" in md, "the gap triple is not rendered")
    check("verification: experiment" in md, "the verification is not rendered")
    check("acceptance:" in md, "the acceptance criterion is not rendered")
    matrix = open(os.path.join(out, "matrix.tsv"), encoding="utf-8").read()
    check(len([l for l in matrix.splitlines() if l]) == 2,
          "matrix should have a header + 1 question row")
    sched = open(os.path.join(out, "SCHEDULE.md"), encoding="utf-8").read()
    check("█" in sched, "the month-bar chart is empty")
    check("t2" in sched and "t1" in sched, "a task is missing from the schedule")
    risks = open(os.path.join(out, "RISKS.md"), encoding="utf-8").read()
    check("rk1" in risks and "trigger" in risks, "the risk table is thin")

    # ---- damages ------------------------------------------------------- #
    for name, (fn, expect) in make_demo.DAMAGE.items():
        d = os.path.join(tmp, "bad_" + name)
        os.makedirs(d, exist_ok=True)
        dump(os.path.join(d, "plan.json"), make_demo.damage(fn))
        rc, _ = run(["check", d])
        got = load(os.path.join(d, "plan-qa.json"))["summary"]["overall"]
        caught = rc != 0 and got == expect
        print(f"damage {name:<24} caught: {'yes' if caught else 'NO'} ({got}, want {expect})")
        check(caught, f"damage {name} gave {got}, wanted {expect}")

    if fails:
        print("\nEXAMPLE FAILED")
        for f in fails:
            print("  - " + f)
        return 1
    print(f"\nEXAMPLE OK  questions={s['questions']} tasks={s['tasks']} "
          f"risks={s['risks_complete']}/{s['risks']} verdict={s['overall']}")
    print(f"artifacts: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
