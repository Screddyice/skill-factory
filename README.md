# Skill Factory

Six workflows for Codex and Claude Code help you check what actually happened and turn recurring work into reusable skills. Each skill includes example requests, expected outcomes and a changelog. Optional Codex hooks can suggest a new skill and ask for approval.

| Ask in your own words | Workflow |
| --- | --- |
| Can this PR merge if one required check was skipped? | [PR readiness](.claude/skills/pr-readiness/SKILL.md) |
| Does this checkout match the handoff? | [Checkout comparison](.claude/skills/checkout-match/SKILL.md) |
| Can this CLI actually read files with the intended account? | [Authenticated access](.claude/skills/connector-proof/SKILL.md) |
| Which installed build is running on my device? | [Installed app check](.claude/skills/installed-app-check/SKILL.md) |
| Is production serving the new footer? | [Live release check](.claude/skills/served-release/SKILL.md) |
| Which weekly task should I turn into a skill first? | [Skill Factory](.claude/skills/skill-factory/SKILL.md) |

## Try it

Use a checkout that preserves symbolic links. The Python helpers use only the standard library. Run them with Python 3.11 or later on macOS or Linux.

```sh
git clone https://github.com/Screddyice/skill-factory.git
cd skill-factory
python3 -B scripts/test.py
python3 -B scripts/test_suggest.py
```

Open the checkout in your client and start a fresh session. Claude Code uses `.claude/skills/` and the Codex entries under `.agents/skills/` link to the same files. Edit the source once.

To use selected skills elsewhere, link their individual directories into your active user skills directory. For example, run this from the checkout for Codex. It leaves existing entries alone.

```sh
mkdir -p "$HOME/.agents/skills"
target="$HOME/.agents/skills/pr-readiness"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then
  ln -s "$PWD/.claude/skills/pr-readiness" "$target"
fi
```

For Claude Code, use the skills directory in your active Claude profile. Review the optional [Codex](codex-routing.md) and [Claude Code](claude-routing.md) routing snippets before adding them to your existing instructions. Adjust paths for your installation.

## Verify automatic selection

In fresh chats, try a prompt from [requests](tests/requests.json) and its [alternate wording](tests/alternate.json) without naming the skill. Check the client trace for the selected skill or a read of its instructions. The negative prompts should leave these skills idle. Compare the answer with a manual result on an authorized example. Keep private examples and receipts outside the repository.

The offline tests check structure, links, correction handling and hook behavior. They do not run a model or verify client discovery.

## Review a correction

1. Identify the responsible skill. Save a local JSON object in `.proposals/change.json` with five strings. Use `before` for one unique passage, `after` for its replacement, `reason` for the changelog and `request` and `expected` for a synthetic regression case.
2. Preview the changes with `python3 scripts/correct.py pr-readiness .proposals/change.json`. Review the full diff for the instructions, changelog and case.
3. Wait for explicit approval of that exact diff. Only then rerun the command with `--approved-id <review-id>`. The ID detects changes to the reviewed content. Human approval is a separate step.
4. Run both test suites and repeat the affected prompt in a fresh chat. Review and publish changes separately.

See [optional local suggestions](SUGGESTIONS.md) to detect recurring tasks without giving the hook permission to create skills.
