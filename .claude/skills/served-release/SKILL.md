---
name: served-release
description: Check whether a specific website or service change is actually served in a named environment. Exclude deploying changes, checking pull requests, local app versions and user authentication.
---
# Verify the live change

1. Pin the environment, target host and route, expected change and candidate revision or artifact. Read the actual serving baseline where permitted. Keep preview and production separate.
2. Inspect an authorized read-only response. Check status, final host, redirects, cache and content. Compare an immutable asset, version marker or exact changed behavior to the candidate. A generic 200 can be a login page or an app shell.
3. If evidence differs, report the narrow mismatch. Handle generated HTML, caching and mixed revisions explicitly. Never purge, restart, roll back or deploy as part of this check.
4. Distinguish built, merged, deployed, served and functionally verified. Claim only the stages evidenced. Give the exact route, finding and smallest remaining check.

## Examples
- Good • “Is the new footer live?” → “The public page still serves the old footer. Preview has the new one.”
- Good • “Which version is serving?” → “Two instances returned different build IDs. Rollout is mixed.”
- Bad • “Deploy this” → declaring it shipped from a successful build.

## Corrections
When corrected on this workflow, fix the current answer and propose a small diff for the responsible skill, changelog and test. Ask before generalizing a one-off. Wait for explicit approval of the diff. If available, use scripts/correct.py in the resolved Skill Factory root to preview the diff. Otherwise show it inline. Keep secrets out. No sending, posting or spending without explicit approval.
