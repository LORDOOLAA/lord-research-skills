#!/usr/bin/env python3
"""Schedule a research project from its task dependencies.

Usage:
  timeline.py --init [--dir DIR]
  timeline.py [--dir DIR] [--deadline YYYY-MM-DD] [--as-of YYYY-MM-DD] [--render] [--json]

Exit codes: 0 fits the deadline, 1 overruns or the graph is broken, 2 bad usage.
"""
import argparse, datetime, json, os, sys

TEMPLATE = """\
start: ""            # YYYY-MM-DD, the first day you can work on this
deadline: ""         # YYYY-MM-DD, the real one
tasks:
  - id: baseline
    name: "Reproduce the strongest baseline"
    days: 10
    depends_on: []
    owner: ""
    done: false
    done_on: ""
  - id: design
    name: "Fix the design and metrics"
    days: 3
    depends_on: []
    owner: ""
    done: false
    done_on: ""
  - id: main-runs
    name: "Main experiment sweep"
    days: 12
    depends_on: [baseline, design]
    owner: ""
    done: false
    done_on: ""
  - id: figures
    name: "Figures and tables"
    days: 4
    depends_on: [main-runs]
    owner: ""
    done: false
    done_on: ""
  - id: draft
    name: "Full draft"
    days: 8
    depends_on: [figures]
    owner: ""
    done: false
    done_on: ""
  - id: advisor-read
    name: "Advisor reads the draft"
    days: 7
    depends_on: [draft]
    owner: ""
    done: false
    done_on: ""
  - id: final
    name: "Revision and submission"
    days: 5
    depends_on: [advisor-read]
    owner: ""
    done: false
    done_on: ""
"""


def parse(d):
    try:
        return datetime.date.fromisoformat(str(d).strip())
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=".")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--deadline", default=None)
    ap.add_argument("--as-of", default=None, help="treat the plan as starting today at the earliest")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.dir, exist_ok=True)
    path = os.path.join(a.dir, "tasks.yaml")
    if a.init:
        if os.path.exists(path):
            print(f"refusing to overwrite {path}", file=sys.stderr)
            return 1
        open(path, "w").write(TEMPLATE)
        print(f"wrote {path}")
        return 0
    if not os.path.exists(path):
        print(f"no tasks.yaml in {a.dir}: run with --init", file=sys.stderr)
        return 2
    try:
        import yaml
        doc = yaml.safe_load(open(path)) or {}
    except ImportError:
        print("pyyaml is required", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"tasks.yaml does not parse: {e}", file=sys.stderr)
        return 1

    today = datetime.date.today()
    start = parse(doc.get("start")) or today
    as_of = parse(a.as_of)
    if as_of and as_of > start:
        start = as_of
    deadline = parse(a.deadline) or parse(doc.get("deadline"))
    tasks = doc.get("tasks") or []
    errors, warnings = [], []
    by_id = {}
    for t in tasks:
        tid = t.get("id")
        if not tid:
            errors.append("a task has no id")
            continue
        if tid in by_id:
            errors.append(f"duplicate task id {tid}")
        by_id[tid] = t
        if not t.get("name"):
            warnings.append(f"{tid}: no name")
        if not t.get("owner"):
            warnings.append(f"{tid}: no owner, which makes it a hope rather than a task")
        if not t.get("days") or int(t.get("days") or 0) <= 0:
            errors.append(f"{tid}: days must be a positive number")
    for t in tasks:
        for d in t.get("depends_on") or []:
            if d not in by_id:
                errors.append(f"{t.get('id')}: depends on unknown task {d}")

    # topological order with cycle detection
    order, state = [], {}

    def visit(tid, stack):
        if state.get(tid) == "done":
            return True
        if state.get(tid) == "visiting":
            errors.append("dependency cycle: " + " -> ".join(stack + [tid]))
            return False
        state[tid] = "visiting"
        for d in by_id[tid].get("depends_on") or []:
            if d in by_id and not visit(d, stack + [tid]):
                return False
        state[tid] = "done"
        order.append(tid)
        return True

    for tid in by_id:
        visit(tid, [])
    if errors:
        for e in errors:
            print(f"ERROR   {e}", file=sys.stderr)
        return 1

    finish_of, start_of = {}, {}
    for tid in order:
        t = by_id[tid]
        s = start
        for d in t.get("depends_on") or []:
            s = max(s, finish_of[d])
        if t.get("done") and parse(t.get("done_on")):
            s = min(s, parse(t.get("done_on")))
            finish = parse(t.get("done_on"))
        else:
            finish = s + datetime.timedelta(days=int(t.get("days")))
        start_of[tid], finish_of[tid] = s, finish
    project_end = max(finish_of.values())
    crit = []
    cur = max(finish_of, key=lambda k: finish_of[k])
    while cur:
        crit.append(cur)
        deps = by_id[cur].get("depends_on") or []
        cur = max(deps, key=lambda d: finish_of[d]) if deps else None

    slack = {}
    for tid in by_id:
        latest_finish = project_end
        dependents = [x for x in by_id if tid in (by_id[x].get("depends_on") or [])]
        if dependents:
            latest_finish = min(start_of[d] for d in dependents)
        slack[tid] = (latest_finish - finish_of[tid]).days

    overrun = None
    if deadline:
        overrun = (project_end - deadline).days

    lines = ["# Timeline", "",
             f"Start: {start}. Projected finish: **{project_end}**"
             + (f". Deadline: {deadline}, {'overrun by ' + str(overrun) + ' days' if overrun and overrun > 0 else 'fits' if deadline else ''}."),
             "", "| Task | Owner | Days | Start | Finish | Slack | Critical |", "|---|---|---|---|---|---|---|"]
    for tid in order:
        t = by_id[tid]
        lines.append(f"| {t.get('name', tid)} | {t.get('owner', '')} | {t.get('days')} | {start_of[tid]} | "
                     f"{finish_of[tid]} | {slack[tid]} | {'yes' if tid in crit else ''} |")
    lines += ["", f"Critical path: **{' -> '.join(reversed(crit))}**", ""]
    cuttable = sorted([t for t in by_id if slack[t] > 0], key=lambda t: -slack[t])
    if cuttable:
        lines += ["## Cut from here, never from the critical path", ""]
        for t in cuttable:
            lines.append(f"- {by_id[t].get('name', t)}: {slack[t]} days of slack")
    if overrun and overrun > 0:
        lines += ["", f"## Overrun", "",
                  f"The plan finishes {overrun} days after the deadline. Either cut "
                  f"{overrun} days from the tasks above, or move the deadline."]
    if warnings:
        lines += ["", "## Warnings", ""] + [f"- {w}" for w in warnings]

    text = "\n".join(lines) + "\n"
    if a.render:
        open(os.path.join(a.dir, "timeline.md"), "w").write(text)
        print(f"wrote {os.path.join(a.dir, 'timeline.md')}")
    if a.json:
        print(json.dumps({"start": str(start), "finish": str(project_end),
                          "deadline": str(deadline) if deadline else None, "overrun_days": overrun,
                          "critical_path": list(reversed(crit)),
                          "tasks": [{"id": t, "start": str(start_of[t]), "finish": str(finish_of[t]),
                                     "slack": slack[t]} for t in order],
                          "warnings": warnings}, indent=2))
    elif not a.render:
        print(text)
    return 1 if (overrun and overrun > 0) else 0


if __name__ == "__main__":
    sys.exit(main())
