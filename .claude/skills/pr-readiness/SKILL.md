---
name: pr-readiness
description: Check whether a particular pull request passed CI or can merge at its current head. Exclude code review, CI repair, merging and deployment.
---
# Can this PR merge?

1. Resolve the upstream owner, repo, PR number, base, draft state and full head SHA. A fork or local branch can have different checks.
2. Read current protections, review requirements, mergeability and all checks on that SHA, including external statuses. For GitHub, start with gh pr view and gh pr checks in the upstream repo. Follow the repo's actual CI policy.
3. Separate passed, failed, pending, missing, skipped and cancelled. A skipped job never counts as a pass. Separate required and optional jobs. A missing gate or unknown policy leaves readiness unresolved. Recheck the SHA before reporting.
4. Lead with the decision and blocker. For an already merged PR give tested head, merge commit and evidence gaps separately. Leave tags, retries, merges and releases to explicitly authorized work.

## Examples
- Good • “Can we merge #42?” → “Wait. Head 31af2c1 still needs the required Mac test.”
- Good • “Did #9 pass?” → “The reported checks passed on 552cad1. It still needs approval.”
- Bad • “Review this diff” → calling it mergeable because the code looks fine.

## Corrections
When corrected on this workflow, fix the current answer and propose a small diff for the responsible skill, changelog and test. Ask before generalizing a one-off. Wait for explicit approval of the diff. If available, use scripts/correct.py in the resolved Skill Factory root to preview the diff. Otherwise show it inline. Keep secrets out. No sending, posting or spending without explicit approval.
