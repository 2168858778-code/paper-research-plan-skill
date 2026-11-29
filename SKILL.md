---
name: weekly-skill
description: >-
  Check a research plan or thesis proposal for the four things reviewers test: the gap is
  written as 已知 / 未知 / 待验证 and each question points at one 待验证 item with a judgement
  criterion (a question that cannot be falsified is reported), every question owns exactly one
  objective, one route whose steps each declare action/input/output, a verification (method
  compatible with the question kind, plus data and baseline) and one outcome with an
  acceptance criterion, the schedule is a dependency graph with no cycle whose predecessors
  finish before successors start and which fits the given period, only declared resources and
  covers every route, and every risk carries a trigger signal, a fallback and a decision month
  inside the period. Use when a task asks to write or audit a research plan, a thesis
  proposal, a 开题报告, or a schedule with milestones and risks. 中文场景：开题报告、
  研究计划书、研究问题与目标、技术路线与阶段计划、风险与备选方案、里程碑与依赖。
---

# 开题报告与研究计划书：立得住，对得上，排得开，说得清

| 题目要求 | 这个 skill 怎么保证 |
|---|---|
| **立得住** | 缺口必须写成 **已知 / 未知 / 待验证** 三段；每个研究问题必须指向一条 `to_verify` 且给出**判定标准**（≥20 字），否则"可证伪"无从谈起 |
| **对得上** | 问题 → 目标 → 路线 → 验证 → 成果 **五环一一对应**：每个问题恰好一个目标；路线每步必须写 action/input/output；验证必须给方法+数据+基线，且**方法与问题类型相容**；成果必须有验收标准 |
| **排得开** | 进度是**依赖图**：依赖必须存在、不许成环、前序必须在后继开始前结束、全部落在周期内、只能用已声明的资源、每条路线都必须被排到、**每个成果必须由某个任务产出** |
| **说得清** | 每条风险必须有触发信号（≥8 字）、备选方案（≥10 字）、决策月份且在周期内、类别合法（data/method/schedule/ethics）；关键论断必须有文献 |

## 它做什么，不做什么

它**不替你选题**。你填 `plan.json`（缺口三段 + 问题 + 五环 + 进度 + 风险 + 文献），它：

1. 校验上面四件事；
2. 输出 `PLAN.md`（缺口 + 每个问题的五环叙述）、`matrix.tsv`（问题×五环，机器可核）、`SCHEDULE.md`（**月份条形图** + 依赖表）、`RISKS.md`（触发/备选/决策点）、`QA.md`。

## 依赖

Python 3.9+，标准库，无模型、无网络。

## 五分钟流程

```bash
python3 "$SKILL_DIR/scripts/plan.py" init -o work/ --title "..." --months 24
#  ... 填 work/plan.json ...
python3 "$SKILL_DIR/scripts/plan.py" check  work/
python3 "$SKILL_DIR/scripts/plan.py" export work/
```

Case 目录：

```bash
python3 "$SKILL_DIR/scripts/run_case.py" prepare --input /input --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" finish  --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" set plan_document=... --cite q1 --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" check   --output /app/output
```

## plan.json

```jsonc
{
  "meta": {"title": "...", "degree": "MSc", "duration_months": 24,
           "resources": {"data": ["ramp log 2026"], "equipment": ["ramp oven"],
                         "personnel": ["supervisor", "student"]}},
  "gap": {"known": ["single-point calibration removes offset at one temperature"],
          "unknown": ["how the coefficient varies between devices"],
          "to_verify": ["whether two-point correction holds across 280-340 K"]},
  "questions": [{"id": "q1", "text": "...", "kind": "causal",
                 "criterion": "residual below 4 mV in all three devices over ten ramps",
                 "gap": "whether two-point correction holds across 280-340 K"}],
  "objectives": [{"id": "o1", "question": "q1", "text": "...",
                  "indicator": {"metric": "residual", "target": 4, "unit": "mV"},
                  "route": "rt1", "outcome": "out1"}],
  "routes": [{"id": "rt1", "question": "q1",
              "steps": [{"action": "mount three cantilevers", "input": "three C-200",
                         "output": "mounted array"}],
              "verification": {"method": "experiment", "data": "ten ramps",
                               "baseline": "single-point calibration at 298 K"}}],
  "outcomes": [{"id": "out1", "type": "paper", "text": "...",
                "criterion": "residual below 4 mV reported for all three devices"}],
  "schedule": [{"id": "t3", "task": "fit and write up", "route": "rt1", "start": 13,
                "end": 20, "depends_on": ["t2"], "milestone": "manuscript draft",
                "produces": "out1", "resources": []}],
  "risks": [{"id": "rk1", "category": "data", "text": "...",
             "trigger": "fewer than six usable ramps by month 10",
             "fallback": "extend the ramp campaign by four months", "decide_by": 10}],
  "references": [{"id": "ref1", "citation": "Li et al. 2020, J. Fab. Metrol. 12:45"}]
}
```

问题类型：`causal` `associational` `descriptive` `theoretical` `design`。
验证方法：`experiment` `quasi_experiment` `analysis` `simulation` `survey` `theory`。
风险类别：`data` `method` `schedule` `ethics`。成果类型：`paper` `dataset` `code` `chapter` `prototype` `report`。
字段字典见 `references/plan-schema.md`。

## 设计取舍

1. **缺口写成三段。** 题面点名"已知—未知—待验证"，把它做成字段后，"综述一遍"就会因为 `to_verify` 为空而被抓。
2. **方法必须与问题类型相容。** 因果关系问题用 survey 结不了，这是可判的；相容表在 `plankit/model.py` 里，可改。
3. **进度是图不是表。** 依赖成环、前序晚于后继开始、超出周期、用了没声明的资源——四条都能机械判。
4. **成果必须由任务产出。** 这条是被一次漏判逼出来的：删掉收尾任务后，路线仍被前面的任务"覆盖"，于是没人发现论文没排期。现在每个成果必须有 `produces` 指向它的任务。
5. **风险要有决策点。** 没有触发信号的风险不是风险，是愿望；决策点还必须在周期内。
6. **检查器对自己做测试**：15 类破坏必须各自被抓。

## 限制

* 不做文献检索：`references` 只校验有没有、格式对不对。
* "可证伪"用**判定标准长度**近似，不判断标准本身是否真的可判。
* 方法-问题相容表是启发式，交叉学科设计可能被判不匹配（可在 model.py 调整）。
* 进度用整数月，不做到日；资源冲突（同一台设备并行占用）不检测。
* 风险只校验三要素齐备，不评估风险等级与备选方案的实际可行性。

## 出错怎么办

| 症状 | 原因 | 处理 |
|-|-|-|
| `gap_not_specific` | 三段缺口不全 / 问题没指向 to_verify / 没判定标准 | 补缺口、补标准 |
| `mismatch` | 五环数量不等或孤立 / 方法用错 / 步骤缺输入输出 / 指标不可测 | 按 `matrix.tsv` 逐环对齐 |
| `schedule_broken` | 依赖成环 / 前序晚于后继 / 超周期 / 资源未声明 / 路线没排 / 成果没任务产出 | 修依赖与区间 |
| `risk_incomplete` | 风险缺触发/备选/决策月份 / 无文献 | 补三要素与文献 |

## 最小示例

```bash
$ python3 "$SKILL_DIR/scripts/plan.py" check work/
OK overall=pass gap={'known': 1, 'unknown': 1, 'to_verify': 1} questions=1 objectives=1
   routes=1/1 scheduled tasks=3 risks=2/2

$ python3 examples/run_example.py
EXAMPLE OK  questions=1 tasks=3 risks=2/2 verdict=pass
```

*(示意输出 —— 来自 `examples/` 的样本，不是评测案例。)* 完整闭环（含 15 类破坏注入）：
`python3 examples/run_example.py`。

更多：`references/plan-schema.md`、`references/method.md`、
`references/limitations.md`、`references/troubleshooting.md`。
