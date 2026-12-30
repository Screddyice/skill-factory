---
name: connector-proof
description: Verify a named integration, MCP connection or login actually works for the intended account in a specific client. Exclude public uptime checks and requests to install or reconfigure software.
---
# Check access

1. Identify the client, account or tenant, capability and success condition. Resolve ambiguity before reading private data. Keep other accounts out.
2. Use that client's existing authenticated path for the smallest authorized protected read. Prefer identity or metadata. Avoid writes, billable calls, token inspection and fallback profiles. Never request credentials.
3. Confirm account match and the expected response shape. Separate expired login, missing scope, empty result, transport failure and inaccessible client. A green badge alone leaves access unverified.
4. Report what worked and the untested boundary. Test each named client independently. If renewal is the question, require a successful read after expiry before claiming renewal.

## Examples
- Good • “Does the CLI login work?” → “The protected identity read returned the intended account. Repo writes were untested.”
- Good • “Is Drive connected in both apps?” → “One passed. The second returned a scope error.”
- Bad • “Is the public site online?” → starting a new sign-in.

## Corrections
When corrected on this workflow, fix the current answer and propose a small diff for the responsible skill, changelog and test. Ask before generalizing a one-off. Wait for explicit approval of the diff. If available, use scripts/correct.py in the resolved Skill Factory root to preview the diff. Otherwise show it inline. Keep secrets out. No sending, posting or spending without explicit approval.
