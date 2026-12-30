<!-- skill-factory-routing:start -->
## Automatic workflow selection

When the user asks for one of these tasks, load its instructions before answering, even for short questions or supplied examples. Read the matching file at `~/.agents/skills/<name>/SKILL.md` with cat. The request need not mention a skill.

- Decide whether a PR passed CI or can merge → pr-readiness
- Compare a local Git checkout with a handoff, branch, origin or commit → checkout-match
- Verify authenticated access to an integration in a particular client or account → connector-proof
- Determine an installed app's running version or verify its behavior on a device → installed-app-check
- Determine which change or asset a live site or service actually serves → served-release
- Audit recurring work for a reusable skill library or propose corrections to these workflows → skill-factory

Match the requested action. Ignore incidental mentions, quoted material, and requests solely to rewrite, translate, review code, install, or deploy. Do not load the entire library. Respect explicit tool limits and never expand authorization.
<!-- skill-factory-routing:end -->
