"""Exports: the plan, the five-ring matrix, a month-bar schedule, and the risk register."""

from __future__ import annotations

import csv
import io
import json
import os
from typing import Any

from . import model as M


def gap_md(p: dict[str, Any]) -> list[str]:
    gap = p.get("gap") or {}
    lines = ["## 已知 — 未知 — 待验证", ""]
    for label, key in (("已知", "known"), ("未知", "unknown"), ("待验证", "to_verify")):
        items = gap.get(key) or []
        lines.append(f"**{label}**")
        lines.append("")
        for it in items or ["*(none)*"]:
            lines.append(f"- {it}")
        lines.append("")
    return lines


def plan_md(p: dict[str, Any], qa: dict | None) -> str:
    meta = p.get("meta") or {}
    lines = [f"# {meta.get('title') or '(untitled)'}", ""]
    if meta.get("degree"):
        lines.append(f"*{meta['degree']} · {meta.get('duration_months')} months*")
        lines.append("")
    if qa:
        s = qa["summary"]
        lines += [f"<sub>{s['questions']} question(s) · {s['objectives']} objective(s) · "
                  f"{s['routes_scheduled']}/{s['routes']} route(s) scheduled · "
                  f"{s['risks_complete']}/{s['risks']} risk(s) complete · "
                  f"verdict `{s['overall']}`</sub>", ""]
    lines += gap_md(p)
    Q = {q["id"]: q for q in p.get("questions") or []}
    O = {o["id"]: o for o in p.get("objectives") or []}
    R = {r["id"]: r for r in p.get("routes") or []}
    X = {x["id"]: x for x in p.get("outcomes") or []}
    lines += ["## 问题 — 目标 — 路线 — 验证 — 成果", ""]
    for q in p.get("questions") or []:
        lines += [f"### {q['id']}. {q['text']}", "",
                  f"- kind: `{q['kind']}` · criterion: {q['criterion']}",
                  f"- gap: {q['gap']}"]
        for o in [x for x in O.values() if x["question"] == q["id"]]:
            ind = o["indicator"]
            r = R.get(o["route"], {})
            x = X.get(o["outcome"], {})
            lines += ["", f"**Objective {o['id']}.** {o['text']}",
                      f"- indicator: {ind.get('metric')} = {ind.get('target')} "
                      f"{ind.get('unit')}",
                      f"- verification: {r.get('verification', {}).get('method')} on "
                      f"{r.get('verification', {}).get('data')} against "
                      f"{r.get('verification', {}).get('baseline')}",
                      f"- outcome: {x.get('type')} — {x.get('text')} "
                      f"(acceptance: {x.get('criterion')})", ""]
            for i, s in enumerate(r.get("steps") or [], 1):
                lines.append(f"  {i}. {s['action']}  *(in: {s['input']} → out: "
                             f"{s['output']})*")
    lines.append("")
    return "\n".join(lines)


def matrix_tsv(p: dict[str, Any]) -> str:
    Q = {q["id"]: q for q in p.get("questions") or []}
    O = {o["id"]: o for o in p.get("objectives") or []}
    R = {r["id"]: r for r in p.get("routes") or []}
    X = {x["id"]: x for x in p.get("outcomes") or []}
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(["question", "kind", "objective", "metric", "target", "unit", "route",
                "verification_method", "verification_data", "outcome", "outcome_type"])
    for q in p.get("questions") or []:
        for o in [x for x in O.values() if x["question"] == q["id"]]:
            r = R.get(o["route"], {})
            x = X.get(o["outcome"], {})
            v = r.get("verification") or {}
            w.writerow([q["id"], q["kind"], o["id"], o["indicator"].get("metric"),
                        o["indicator"].get("target"), o["indicator"].get("unit"),
                        o["route"], v.get("method"), v.get("data"), o["outcome"],
                        x.get("type")])
    return buf.getvalue()


def schedule_md(p: dict[str, Any]) -> str:
    duration = (p.get("meta") or {}).get("duration_months") or 0
    lines = ["# Schedule", ""]
    if duration:
        step = max(1, round(duration / 12)) if duration > 12 else 1
        ticks = list(range(1, int(duration) + 1, step))
        lines += ["| task | " + " | ".join(f"m{t}" for t in ticks) + " | milestone |",
                  "|---|" + "---|" * len(ticks) + "---|"]
        for t in p.get("schedule") or []:
            cells = []
            for tick in ticks:
                nxt = tick + step
                active = isinstance(t.get("start"), int) and isinstance(t.get("end"), int) \
                    and t["start"] < nxt and t["end"] >= tick
                cells.append("█" if active else " ")
            lines.append(f"| {t['id']}: {t['task']} | " + " | ".join(cells) + " | "
                         f"{t['milestone']} |")
        lines.append("")
    lines += ["| id | task | depends on | months | route | produces | resources |",
              "|---|---|---|---|---|---|---|"]
    for t in p.get("schedule") or []:
        lines.append(f"| {t['id']} | {t['task']} | {', '.join(t['depends_on']) or '--'} | "
                     f"{t.get('start')}–{t.get('end')} | {t['route'] or '--'} | "
                     f"{t.get('produces') or '--'} | {', '.join(t['resources']) or '--'} |")
    return "\n".join(lines) + "\n"


def risks_md(p: dict[str, Any]) -> str:
    lines = ["# Risk register", "",
             "| id | category | risk | trigger | fallback | decide by |", "|---|---|---|---|---|---|"]
    for r in p.get("risks") or []:
        lines.append(f"| {r['id']} | {r['category']} | {r['text']} | "
                     f"{r['trigger'] or '**missing**'} | {r['fallback'] or '**missing**'} | "
                     f"{r.get('decide_by') or '**missing**'} |")
    return "\n".join(lines) + "\n"


def qa_md(qa: dict) -> str:
    s = qa["summary"]
    lines = ["# Plan QA", "", f"verdict: **{s['overall']}**", "",
             "| check | value |", "|---|---|"]
    for k in ("questions", "questions_with_criterion", "objectives", "routes",
              "routes_with_verification", "outcomes", "outcomes_with_criterion", "tasks",
              "routes_scheduled", "parallel_tasks", "risks", "risks_complete",
              "references"):
        lines.append(f"| {k} | {s.get(k)} |")
    if s.get("gap"):
        lines.append("")
        for k, v in s["gap"].items():
            lines.append(f"| gap.{k} | {v} |")
    if qa.get("human_review"):
        lines += ["", "## needs a human", "", "| where | reason | action |", "|---|---|---|"]
        seen = set()
        for c in qa["human_review"]:
            if c["reason"] in seen:
                continue
            seen.add(c["reason"])
            lines.append(f"| {c['where']} | {c['reason']} | {c['action']} |")
    return "\n".join(lines) + "\n"


def write_all(outdir: str, p: dict[str, Any], qa: dict | None) -> dict[str, str]:
    os.makedirs(outdir, exist_ok=True)
    written: dict[str, str] = {}

    def put(name: str, text: str) -> None:
        path = os.path.join(outdir, name)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        written[name] = path

    put("PLAN.md", plan_md(p, qa))
    put("matrix.tsv", matrix_tsv(p))
    put("SCHEDULE.md", schedule_md(p))
    put("RISKS.md", risks_md(p))
    if qa:
        put("QA.md", qa_md(qa))
        put("plan-qa.json", json.dumps(qa, ensure_ascii=False, indent=1))
    return written
