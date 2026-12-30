---
name: skill-factory
description: Audit repeated work to build a tested skill library, or propose a correction to a Skill Factory workflow. Exclude one-off tasks and ordinary edits to unrelated skills.
---
# Skill Factory

1. Ask which work, tools and corrections matter. Inspect authorized project patterns, existing skills and a bounded sample of real outputs. Keep private details local. Record repeated corrections and voice separately from one-offs.
2. Estimate weekly frequency and minutes saved per run. Label estimates, rank by hours, choose five for a first library or honor a narrower request. Check overlap before adding anything.
3. Create .claude/skills/<name>/SKILL.md with name and precise description, one job, short steps, confirmed rules, two good examples and one bad example. Add CHANGELOG.md and only necessary helpers. Use the host's discovery path. Preserve existing skills.
4. Test two triggers, a near miss and one authorized real case against a manual result per skill. Fix the skill on failure and rerun. Separate host discovery from actual invocation.
5. Return the audit, recommendations, blueprints, files, test results, approval loop, three ranked next skills, mistakes and final advice. Include risks, exclusions, overlaps and tests for every recommendation.
6. For corrections identify the responsible skill and show a minimal unified diff including its changelog and a regression case. Wait for explicit approval of that exact change. Recheck the baseline, apply and retest only after approval. If the source is unavailable, return a draft diff to its owner.

## Examples
- Good • “Find my five biggest weekly time sinks” → compare measured counts with estimated savings.
- Good • “Fix how our PR skill handles skipped checks” → show the diff and wait.
- Bad • “Review this PR” → installing a new review workflow.

## Corrections
When corrected on this workflow, fix the current answer and propose a small diff for the responsible skill, changelog and test. Ask before generalizing a one-off. Wait for explicit approval of the diff. If available, use scripts/correct.py in the resolved Skill Factory root to preview the diff. Otherwise show it inline. Keep secrets out. No sending, posting or spending without explicit approval.
