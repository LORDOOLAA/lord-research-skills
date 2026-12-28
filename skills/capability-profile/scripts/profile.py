#!/usr/bin/env python3
"""Build and check a capability profile, and test a plan against it.

Usage:
  profile.py --init [--dir DIR]
  profile.py --check [--dir DIR]
  profile.py --plan PLAN [--dir DIR]
  profile.py --minimal [--dir DIR]
  profile.py --template-plan [--dir DIR]

Exit codes: 0 clean, 1 problems found, 2 bad usage.
"""
import argparse, datetime, json, os, sys

TEMPLATE = """\
# What this project actually has. Fill it in by asking, not by assuming.
# "unknown" is a value: the checker treats it as a blocker, never as zero.
project: ""
updated: ""

compute:
  devices:
    - name: ""              # how you refer to it: lab-3090-1
      kind: ""              # the model: RTX 3090, A100 80GB
      vram_gb: 0
      count: 1
      hours_per_week: 0     # hours you can actually book, not hours it exists
      shared_with: ""       # who else books it
      notes: ""
  cloud:
    provider: ""
    budget_usd: 0
    gpu_hours_available: 0

equipment:
  - name: ""                # the instrument, by name: Zeiss LSM 880, not "a microscope"
    location: ""
    access: ""              # own | shared | booked | external | none
    hours_per_week: 0
    notes: ""

software:
  - name: ""
    version: ""
    licence: ""             # open | site | seat | none
    seats: 1
    expires: ""

data:
  - name: ""
    access: ""              # owned | licensed | public | restricted | none
    conditions: ""          # DUA, IRB, embargo, citation requirement
    size_gb: 0
    location: ""

people:
  - name: ""
    role: ""                # pi | student | ra | collaborator | advisor
    hours_per_week: 0
    weeks: 0

money:
  total_usd: 0
  committed_usd: 0
  notes: ""

time:
  start: ""                 # YYYY-MM-DD
  deadline: ""              # YYYY-MM-DD
  hours_per_week_available: 0   # your own hours, the scarcest number here
"""

PLAN_TEMPLATE = """\
# What the study needs. Anything not listed is not required.
name: ""
requires:
  gpu_hours: 0
  vram_gb: 0
  devices: []               # device names from capabilities.yaml
  equipment: []             # instrument names
  software: []              # software names
  data: []                  # dataset names
  people: []                # [{name: "x", hours: 120}]
  cost_usd: 0
  weeks: 0
"""

def load(path):
    try:
        import yaml
    except ImportError:
        sys.exit("pyyaml is required: pip install pyyaml")
    if not os.path.exists(path):
        return None
    with open(path) as f:
        try:
            return yaml.safe_load(f) or {}
        except Exception as e:
            sys.exit("%s does not parse: %s" % (path, e))

def is_blank(v):
    return v is None or (isinstance(v, str) and v.strip() in ("", "unknown", "Unknown", "UNKNOWN"))

def num(v, default=0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default

def date(s):
    try:
        return datetime.date.fromisoformat(str(s))
    except Exception:
        return None

def check_profile(p):
    problems, warnings = [], []
    if is_blank(p.get("project")):
        problems.append("project: no name. One line, so the profile is findable.")
    c = p.get("compute") or {}
    devices = c.get("devices") or []
    cloud = c.get("cloud") or {}
    if not devices and not num(cloud.get("gpu_hours_available")):
        warnings.append("compute: no device and no cloud hours. If the work needs compute at all, this is the first thing to fix.")
    for d in devices:
        n = d.get("name") or "?"
        if is_blank(d.get("name")): problems.append("compute: a device with no name. A device you cannot refer to is not in the profile.")
        if is_blank(d.get("kind")): problems.append("compute/%s: no model. 'a GPU' is not a capability." % n)
        if num(d.get("vram_gb")) <= 0: problems.append("compute/%s: no VRAM. This is what decides which models fit." % n)
        if num(d.get("count")) <= 0: problems.append("compute/%s: count is zero." % n)
        if num(d.get("hours_per_week")) <= 0: problems.append("compute/%s: no bookable hours per week. Hours it exists are not hours you can use." % n)
    if not is_blank(cloud.get("provider")) and num(cloud.get("budget_usd")) <= 0 and num(cloud.get("gpu_hours_available")) <= 0:
        warnings.append("compute/cloud: a provider is named but there is no budget and no hours.")
    for e in p.get("equipment") or []:
        n = e.get("name") or "?"
        if is_blank(e.get("name")): problems.append("equipment: an item with no name. Name the instrument.")
        if is_blank(e.get("access")): problems.append("equipment/%s: access unknown. own, shared, booked, external or none." % n)
        elif e.get("access") == "none": warnings.append("equipment/%s: access is none. It does not exist for this project." % n)
        elif num(e.get("hours_per_week")) <= 0: warnings.append("equipment/%s: access is %s but no hours per week." % (n, e.get("access")))
    for s in p.get("software") or []:
        n = s.get("name") or "?"
        if is_blank(s.get("name")): problems.append("software: an item with no name.")
        if is_blank(s.get("licence")): problems.append("software/%s: licence unknown. A licence you have not checked is a licence you may not have." % n)
        elif s.get("licence") == "none": warnings.append("software/%s: licence is none. It cannot be used in the study as written." % n)
        if num(s.get("seats"), 1) <= 0: problems.append("software/%s: zero seats." % n)
    for d in p.get("data") or []:
        n = d.get("name") or "?"
        if is_blank(d.get("name")): problems.append("data: a dataset with no name.")
        if is_blank(d.get("access")): problems.append("data/%s: access unknown. owned, licensed, public, restricted or none." % n)
        elif d.get("access") in ("none", "restricted") and is_blank(d.get("conditions")):
            problems.append("data/%s: access is %s and no condition is written down. Name the DUA, the IRB approval or the embargo." % (n, d.get("access")))
    for m in p.get("people") or []:
        n = m.get("name") or "?"
        if is_blank(m.get("name")): problems.append("people: a person with no name.")
        if num(m.get("hours_per_week")) <= 0: problems.append("people/%s: no hours per week." % n)
        if num(m.get("weeks")) <= 0: problems.append("people/%s: no weeks. Hours without weeks is not a budget." % n)
    mo = p.get("money") or {}
    if num(mo.get("total_usd")) <= 0: warnings.append("money: no total. If nothing is being spent, say so with 0 committed and a note.")
    if num(mo.get("committed_usd")) > num(mo.get("total_usd")):
        problems.append("money: committed exceeds total. That is already an overdraft.")
    t = p.get("time") or {}
    if num(t.get("hours_per_week_available")) <= 0: problems.append("time: no hours per week available. This is the constraint that decides the rest.")
    sd, dd = date(t.get("start")), date(t.get("deadline"))
    if not dd: problems.append("time: no deadline, or not YYYY-MM-DD. A project without a date has no size.")
    if sd and dd and sd > dd: problems.append("time: start is after the deadline.")
    return problems, warnings

def weeks_left(t, today=None):
    dd = date(t.get("deadline"))
    if not dd: return 0
    today = today or datetime.date.today()
    return max(0, (dd - today).days / 7.0)

def check_plan(p, plan):
    problems = []
    req = plan.get("requires") or {}
    c = p.get("compute") or {}
    devices = c.get("devices") or []
    cloud = c.get("cloud") or {}
    t = p.get("time") or {}
    weeks = num(req.get("weeks")) or weeks_left(t)
    named = req.get("devices") or []
    pool = [d for d in devices if not named or d.get("name") in named]
    for n in named:
        if n not in [d.get("name") for d in devices]:
            problems.append("device %r is not in the profile. It does not exist for this project." % n)
    if named and not pool:
        problems.append("none of the named devices exist: %s" % ", ".join(named))
    if devices:
        biggest = max(devices, key=lambda d: num(d.get("vram_gb")))
        if num(req.get("vram_gb")) > num(biggest.get("vram_gb")):
            problems.append("needs %s GB of VRAM; the largest device is %s with %s GB." % (req.get("vram_gb"), biggest.get("name"), biggest.get("vram_gb")))
    elif num(req.get("vram_gb")):
        problems.append("needs %s GB of VRAM; the profile lists no device at all." % req.get("vram_gb"))
    cap = sum(num(d.get("hours_per_week")) * num(d.get("count"), 1) for d in pool) * weeks
    cap += num(cloud.get("gpu_hours_available"))
    if num(req.get("gpu_hours")) > cap:
        problems.append("needs %s GPU-hours; %.0f are available in %s weeks on %s." % (
            req.get("gpu_hours"), cap, ("%.1f" % weeks).rstrip("0").rstrip("."),
            ", ".join(d.get("name") for d in pool) or "nothing"))
    eq = {e.get("name"): e for e in (p.get("equipment") or [])}
    for n in req.get("equipment") or []:
        if n not in eq: problems.append("equipment %r is not in the profile." % n)
        elif eq[n].get("access") == "none": problems.append("equipment %r exists but access is none." % n)
    sw = {s.get("name"): s for s in (p.get("software") or [])}
    for n in req.get("software") or []:
        if n not in sw: problems.append("software %r is not in the profile." % n)
        elif sw[n].get("licence") == "none": problems.append("software %r has no licence." % n)
    dt = {d.get("name"): d for d in (p.get("data") or [])}
    for n in req.get("data") or []:
        if n not in dt: problems.append("dataset %r is not in the profile." % n)
        elif dt[n].get("access") in ("none", "restricted"):
            problems.append("dataset %r is %s: %s" % (n, dt[n].get("access"), dt[n].get("conditions") or "no condition recorded"))
    pp = {m.get("name"): m for m in (p.get("people") or [])}
    for want in req.get("people") or []:
        n, hours = want.get("name"), num(want.get("hours"))
        if n not in pp: problems.append("person %r is not in the profile." % n); continue
        avail = num(pp[n].get("hours_per_week")) * num(pp[n].get("weeks"))
        if hours > avail: problems.append("%s needs %s hours; %s are available." % (n, hours, avail))
    mo = p.get("money") or {}
    remaining = num(mo.get("total_usd")) - num(mo.get("committed_usd"))
    if num(req.get("cost_usd")) > remaining:
        problems.append("needs $%s; $%s remains of the budget." % (req.get("cost_usd"), remaining))
    wl = weeks_left(t)
    if num(req.get("weeks")) > wl:
        problems.append("needs %s weeks; %s remain before the deadline." % (req.get("weeks"), ("%.1f" % wl).rstrip("0").rstrip(".")))
    return problems

def minimal(p):
    c = p.get("compute") or {}; t = p.get("time") or {}; mo = p.get("money") or {}
    devices = c.get("devices") or []
    wl = weeks_left(t)
    cap = sum(num(d.get("hours_per_week")) * num(d.get("count"), 1) for d in devices) * wl + num((c.get("cloud") or {}).get("gpu_hours_available"))
    vram = max([num(d.get("vram_gb")) for d in devices] or [0])
    people = sum(num(m.get("hours_per_week")) * num(m.get("weeks")) for m in (p.get("people") or []))
    usable = [d.get("name") for d in (p.get("data") or []) if d.get("access") in ("owned", "licensed", "public")]
    print("The envelope, as written down")
    print("  GPU-hours before the deadline : %.0f" % cap)
    print("  largest single device VRAM    : %s GB" % (vram or "none"))
    print("  person-hours                  : %.0f" % people)
    print("  money remaining               : $%.0f" % (num(mo.get("total_usd")) - num(mo.get("committed_usd"))))
    print("  weeks left                    : %s" % (("%.1f" % wl).rstrip("0").rstrip(".") or "0"))
    print("  datasets with legal access    : %s" % (", ".join(usable) or "none"))
    print()
    print("The smallest study that still answers the question")
    print("  1. One dataset from the legally usable list. Not two.")
    print("  2. One baseline you can reproduce, and one comparison.")
    print("  3. Three seeds if the metric is noisy; one if it is deterministic, and say why.")
    print("  4. The smallest model that fits the VRAM above, not the one in the related work.")
    print("  5. One ablation, the one the claim depends on. The rest go in the limitations.")
    print("  6. Budget half the GPU-hours the estimate says. The other half is debugging.")
    print()
    print("If that does not fit, shrink the claim, not the honesty: a narrower question answered")
    print("inside the envelope is a paper; a wide one that cannot run is a proposal.")

def main():
    ap = argparse.ArgumentParser(description="Capability and constraint profile")
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--plan")
    ap.add_argument("--minimal", action="store_true")
    ap.add_argument("--template-plan", action="store_true")
    ap.add_argument("--dir", default=".")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cap = os.path.join(a.dir, "capabilities.yaml")
    if a.init:
        if os.path.exists(cap):
            sys.exit("capabilities.yaml already exists: edit it, or move it first")
        open(cap, "w").write(TEMPLATE)
        print("wrote", cap)
        print("Fill it in by asking. Run --check when the blanks are gone.")
        return 0
    if a.template_plan:
        out = os.path.join(a.dir, "plan.yaml")
        if os.path.exists(out): sys.exit("plan.yaml already exists")
        open(out, "w").write(PLAN_TEMPLATE); print("wrote", out); return 0
    p = load(cap)
    if p is None:
        sys.exit("no capabilities.yaml in %s: run with --init" % a.dir)
    if a.check or (not a.plan and not a.minimal):
        problems, warnings = check_profile(p)
        if a.json:
            print(json.dumps({"problems": problems, "warnings": warnings}, indent=1))
        else:
            for w in warnings: print("WARN ", w)
            for pr in problems: print("BLOCK", pr)
            print("%d blockers, %d warnings" % (len(problems), len(warnings)))
        if problems: return 1
    if a.plan:
        plan = load(a.plan)
        if plan is None: sys.exit("no such plan file: %s" % a.plan)
        problems = check_plan(p, plan)
        if a.json: print(json.dumps({"plan": plan.get("name", ""), "problems": problems}, indent=1))
        else:
            for pr in problems: print("BLOCK", pr)
            print("%d unmet requirements" % len(problems))
        if problems: return 1
    if a.minimal:
        minimal(p)
    return 0

if __name__ == "__main__":
    sys.exit(main())
