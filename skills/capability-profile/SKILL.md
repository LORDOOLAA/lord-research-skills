---
name: capability-profile
description: "Write down what the researcher actually has before anything is planned: compute (which GPUs, how much VRAM, how many, how many bookable hours, cloud budget), instruments and lab equipment by name, software and licences, datasets they can legally access, people and their hours, money, and time. Use at the start of a project, before a design, a proposal or a grant, when an advisor asks whether something is feasible, or when a plan needs checking against reality. Builds the profile by asking, checks any plan against it and names the specific item that does not exist, and cuts a study down to the smallest version that still answers the question with what is on hand."
license: unset
metadata:
  origin: original
  written-by: this repository
stage: before the question
---

# Capability profile

> Original work. This skill is not vendored from another repository. Everything else in `skills/` is credited in `CREDITS.md`; this one is ours.

Every plan is a claim about resources, and most of them are wrong in the same way: eight A100s that turn out to be two 3090s shared with another group, a dataset that needs a data-use agreement nobody has signed, an instrument that exists in a different building, a collaborator with four hours a week. The project does not fail at the experiment. It fails at the first sentence of the design, and nobody notices for two months.

This skill writes the envelope down first, then makes every later plan fit inside it or say plainly what it is assuming.

## Procedure

1. **Build the profile by asking.**

   ```bash
   python3 scripts/profile.py --init --dir .
   ```

   This writes `capabilities.yaml`. Fill it in by asking the person who knows, one section at a time. The questions that actually get answers:

   - **Compute.** Which machines, by name? What card, and how much VRAM? How many of each? How many hours a week can you book, not how many it exists? Who else books them? Is there cloud credit, and how much?
   - **Equipment.** Which instruments, by name and location? Owned, shared, booked through someone, or external? How many hours a week do you actually get?
   - **Software.** What is installed, which version, and under what licence? Site licence, single seat, or nothing? When does it expire?
   - **Data.** Which datasets, and under what access: owned, licensed, public, restricted? For restricted, what is the condition: a DUA, IRB approval, an embargo, a citation requirement? How big, and where does it live?
   - **People.** Who is on this, in what role, how many hours a week, for how many weeks? The advisor's reading time is one of these numbers.
   - **Money.** What is the total, and what is already committed? Travel and fees count.
   - **Time.** The start date, the deadline, and your own hours per week. This is the constraint that decides the rest.

   Do not guess any of it. `unknown` is a value: the checker treats it as a blocker, never as zero. A blank is a question you have not asked yet.

2. **Check the profile.**

   ```bash
   python3 scripts/profile.py --check
   ```

   It reports blockers, not opinions: a device with no VRAM, hours with no weeks, a licence nobody checked, a budget already overdrawn, a deadline that does not parse. Fix those before anything is planned on top of them.

3. **Test a plan against it.**

   ```bash
   python3 scripts/profile.py --template-plan     # writes plan.yaml
   python3 scripts/profile.py --plan plan.yaml
   ```

   Every requirement is matched against the profile, and anything unmet is named specifically: not "insufficient compute" but `needs 2400 GPU-hours; 0 are available in 20 weeks on nothing`, and not "data access issue" but `dataset 'MIMIC-IV' is restricted: credentialed access, DUA not signed yet`. A plan that cannot run should fail here, in one line, before anyone writes code.

4. **Cut to the smallest study that still answers the question.**

   ```bash
   python3 scripts/profile.py --minimal
   ```

   It prints the envelope in numbers, then the reduction ladder: one dataset from the legally usable list, one reproducible baseline and one comparison, three seeds if the metric is noisy, the smallest model that fits the VRAM, one ablation, and half the estimated GPU-hours because the other half is debugging.

   If the reduced study still does not fit, the claim shrinks, not the honesty. A narrower question answered inside the envelope is a paper. A wide one that cannot run is a proposal.

5. **Hand the envelope on.** Every skill that plans something records what it assumed, in its own output:

   ```yaml
   assumes:
     - lab-3090-1 x2, 30 h/week, 12 weeks      # from capabilities.yaml
     - "field photos 2025" only                # MIMIC-IV is restricted, DUA unsigned
   ```

   The assumption list is what a reviewer reads when the numbers look too good, and what the next person reads when the GPUs are taken away.

## What the checker catches

- A device with no name, no model, no VRAM, or no bookable hours. Hours a machine exists are not hours you can use.
- Equipment that is listed but has `access: none`, or access with no hours.
- Software whose licence nobody checked, or zero seats.
- Data marked `restricted` or `none` with no condition written down. The condition is the thing you will be asked for.
- People with hours but no weeks, or weeks but no hours.
- A budget whose committed total already exceeds its total.
- No deadline, a deadline that does not parse, or a start after it.
- On a plan: a named device, instrument, package or dataset that is not in the profile; more GPU-hours, VRAM, person-hours, money or weeks than the envelope holds.

## Rules

- **Unknown is not zero.** A blank field blocks the plan; it does not silently become a small number.
- **Bookable hours, not installed capacity.** A machine shared with two other students at 30 hours a week is a 30-hour machine.
- **Legal access is a hard constraint.** A dataset you cannot legally use does not exist for this project, however public its download page looks.
- **Name the item.** "Not enough compute" is not a finding. "Needs 80 GB of VRAM; the largest device is lab-3090-1 with 24 GB" is.
- **The envelope is dated.** It changes: someone graduates, a grant ends, a machine dies. Re-run the check when a plan slips, and put `updated:` on the profile when you do.
- **Write the assumption, not the hope.** Every downstream plan says which entries of the profile it relies on, so a wrong envelope is a one-line fix instead of a rewrite.
