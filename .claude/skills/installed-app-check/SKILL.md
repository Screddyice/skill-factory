---
name: installed-app-check
description: Verify the version or user-visible behavior of an already installed desktop or mobile app on a named device. Exclude web deployments, connector authentication and requests only to build or install.
---
# Test the installed app

1. Define the requested interaction and observable result on the intended device. Identify the installed path or bundle ID, installed version and currently running version separately. Check for duplicate or preview copies.
2. Protect active work, windows and drafts. Use an authorized read-only interface or a reversible local test. Respect device-control locks. Ask before disruptive actions, permission changes or sending anything.
3. Exercise the exact interaction if requested. Check what the user actually sees, including the destination and duplicate windows when relevant. A build, fixture or simulator only establishes that stage.
4. State version, action, observed result and anything blocked. If the request only asks about versions, stop after that comparison. Leave replacement, restart and settings alone.

## Examples
- Good • “Did the new build start?” → “Version 18 is installed. The running process still reports 17.”
- Good • “Does that link open once?” → “One foreground tab opened at the requested URL.”
- Bad • “Build the installer” → replacing a running app and discarding a draft.

## Corrections
When corrected on this workflow, fix the current answer and propose a small diff for the responsible skill, changelog and test. Ask before generalizing a one-off. Wait for explicit approval of the diff. If available, use scripts/correct.py in the resolved Skill Factory root to preview the diff. Otherwise show it inline. Keep secrets out. No sending, posting or spending without explicit approval.
