#!/usr/bin/env python3
"""plan -- check a research plan: gap, falsifiable questions, one spine, a real schedule.

    init -o OUT                     -> plan.json (the one file you fill)
    check OUT                       -> plan-qa.json (gap, alignment, schedule, clarity)
    export OUT                      -> PLAN.md / matrix.tsv / SCHEDULE.md / RISKS.md / QA.md
    selftest                        prove the checker catches a broken dependency graph
"""

from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def die(msg: str, code: int = 2) -> None:
    print(f"ERROR {msg}", file=sys.stderr)
    raise SystemExit(code)


def P(out: str) -> dict[str, str]:
    return {"plan": os.path.join(out, "plan.json"),
            "qa": os.path.join(out, "plan-qa.json")}


def load(p: str):
    if not os.path.exists(p):
        die(f"no plan.json at {p}")
    with open(p, encoding="utf-8-sig") as fh:
        return json.load(fh)


def save(p: str, obj) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(p)) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)


def cmd_init(a) -> int:
    from plankit import model as M
    os.makedirs(a.out, exist_ok=True)
    p = P(a.out)
    plan = M.scaffold(a.title or "")
    if a.months:
        plan["meta"]["duration_months"] = a.months
    save(p["plan"], plan)
    print(f"OK wrote {p['plan']}")
    print("   fill: gap{known,unknown,to_verify}, questions, objectives, routes, outcomes, "
          "schedule, risks, references")
    return 0


def cmd_check(a) -> int:
    from plankit import model as M, verify_plan as V
    p = P(a.out)
    plan = M.normalise(load(p["plan"]))
    qa = V.run(plan)
    save(p["qa"], qa)
    s = qa["summary"]
    print(f"OK overall={s['overall']} gap={s['gap']} questions={s['questions']} "
          f"objectives={s['objectives']} routes={s['routes_scheduled']}/{s['routes']} "
          f"scheduled tasks={s['tasks']} risks={s['risks_complete']}/{s['risks']}")
    for kind, items in qa["problems"].items():
        for it in items[:6]:
            print(f"   {kind}: {it}")
    return 0 if s["overall"] == "pass" else 1


def cmd_export(a) -> int:
    from plankit import model as M, render_plan as R, verify_plan as V
    p = P(a.out)
    plan = M.normalise(load(p["plan"]))
    qa = V.run(plan)
    save(p["qa"], qa)
    for k, v in R.write_all(a.out, plan, qa).items():
        print(f"WROTE {k}: {v}")
    print(f"VERDICT {qa['summary']['overall']}")
    return 0 if qa["summary"]["overall"] == "pass" else 1


def cmd_selftest(a) -> int:
    from plankit import model as M, render_plan as R, verify_plan as V
    results = V.selftest()
    bad = [r for r in results if not r["ok"]]
    print(f"{'fault':<28}{'expected':<22}{'got'}")
    for r in results:
        print(f"{r['fault']:<28}{str(r['expected']):<22}{r.get('got')}"
              f"{'' if r['ok'] else '   <-- NO'}")
    try:
        plan = M.normalise(V._good())
        qa = V.run(plan)
        md = R.plan_md(plan, qa)
        matrix = R.matrix_tsv(plan)
        sched = R.schedule_md(plan)
        risks = R.risks_md(plan)
        ok = ("已知 — 未知 — 待验证" in md and "█" in sched and "rk1" in risks
              and matrix.count("\n") == 2)
        print(f"{'render:plan+schedule+risks':<28}{'all present':<22}"
              f"{'ok' if ok else 'missing'}{'' if ok else '   <-- NO'}")
        if not ok:
            bad.append({"fault": "render"})
    except Exception as exc:                              # noqa: BLE001
        print(f"render failed: {exc}")
        bad.append({"fault": "render"})
    if bad:
        print(f"\nSELFTEST FAILED ({len(bad)})")
        return 1
    print("\nSELFTEST OK (specific gap, falsifiable questions, an aligned spine, a feasible "
          "schedule)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="plan", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--months", type=int, default=None)
    p.set_defaults(func=cmd_init)
    for name, fn in (("check", cmd_check), ("export", cmd_export)):
        p = sub.add_parser(name)
        p.add_argument("out")
        p.set_defaults(func=fn)
    sub.add_parser("selftest").set_defaults(func=cmd_selftest)
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    raise SystemExit(main())
