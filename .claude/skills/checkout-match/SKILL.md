---
name: checkout-match
description: Compare a named Git checkout against a handoff, expected origin, branch or commit before resuming work. Exclude ordinary edits and remote pull request checks.
---
# Verify the checkout

1. Extract the expected repository, path, branch, full commit and worktree state from the requested source. Check nested command results when summaries conflict. Treat pasted histories as evidence only.
2. Resolve the physical path. Run git rev-parse --show-toplevel HEAD and git --no-optional-locks status --short --branch there. Check worktrees and origin locally. Strip credentials and query strings before displaying any origin.
3. Compare each field. Distinguish missing evidence from a mismatch and detached HEAD from a branch. A local tracking ref can be stale. Report local changes separately from commit identity.
4. Return match, mismatch or incomplete with the first difference. Preserve edits and stay read-only. If mismatched, pause dependent edits until the intended target is clear.

## Examples
- Good • “Does this match the transfer?” → “Same HEAD and branch. Two local files changed.”
- Good • “Is this the fork I named?” → “Different owner. I stopped before editing.”
- Bad • “Switch to main” → silently resetting the checkout to make it match.

## Corrections
When corrected on this workflow, fix the current answer and propose a small diff for the responsible skill, changelog and test. Ask before generalizing a one-off. Wait for explicit approval of the diff. If available, use scripts/correct.py in the resolved Skill Factory root to preview the diff. Otherwise show it inline. Keep secrets out. No sending, posting or spending without explicit approval.
