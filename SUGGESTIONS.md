# Optional Codex suggestions

The hook reads one JSON event from standard input and returns a hint to the current turn. It never calls a model, searches lessons, reads transcripts or edits skills. The assistant decides whether the pattern merits a suggestion and must ask for explicit approval first.

## Enable locally

1. Review [the hook](scripts/suggest.py) and [the approval rules](codex-suggestions.md). Add the rules to your existing Codex instructions if you want suggestions.
2. Create a private state directory and a JSON list of project labels to exclude. The example below only creates a new file. Replace the example label with your exclusions or use `[]` to opt in without extra exclusions.

```sh
(
  umask 077
  state="$HOME/.local/state/skill-factory"
  mkdir -p "$state"
  set -C
  printf '%s\n' '["example-private-project"]' > "$state/exclusions.json"
)
```

3. Merge the following entries into the matching arrays in your Codex hooks configuration. Replace both absolute paths with reviewed, trusted locations. Quote paths containing spaces. Preserve existing hooks and approve the commands in your client only after review.

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {"type": "command", "command": "/path/to/python3 -I -B /path/to/skill-factory/scripts/suggest.py", "timeout": 2}
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "^(mcp__corpus__corpus_search|mcp__codex_apps__smart_agents(_recovery)?_+mcp_corpus_corpus_search|corpus_search)$",
        "hooks": [
          {"type": "command", "command": "/path/to/python3 -I -B /path/to/skill-factory/scripts/suggest.py", "timeout": 2}
        ]
      }
    ]
  }
}
```

The second entry is optional. It observes recognized lesson IDs from successful Corpus or Smart Agents searches that the user has already enabled. For an IDE using Codex, confirm which Codex profile it launches and check that both intended hooks are enabled there.

## What to expect

- Three similar requests in a rolling 30-day window can trigger a hint. Three separate conversations returning the same lesson can also trigger one. Repeated search hits alone do not establish that a problem recurred.
- Similarity uses overlapping words and common synonyms. The hook suppresses repeats while a matching hint remains in the window. A hint can be dismissed by the model. It grants no approval.
- The default personal scope pools `~/projects/SRC`, `~/projects/codex-workspaces` and Screddy IDE scratch chats under `~/.screddys-ide/scratch`. Other projects under `~/projects` use the first two path components below that directory. Other locations use the resolved working directory. Review these boundaries before enabling.
- The hook stores keyed hashes of scope, event identifiers, terms and lesson IDs, with timestamps, hint flags and the local key, in `signals.sqlite3`. Protect the database as private data. Expired rows are pruned during subsequent eligible events.
- Exclusion matching ignores case and punctuation. The hook stays idle if the list is missing or malformed, or if the list or state directory is accessible by other users. Built-in sensitive keyword filters are imperfect. Leave the hook off for sensitive work.

Pause by creating `~/.local/state/skill-factory/paused`. Remove that marker to resume. To disable permanently, remove just these hook entries from your client.

Run `python3 -B scripts/test_suggest.py` for isolated checks. For a live check, try three variations of a synthetic weekly task in fresh chats in the same scope. Inspect the third turn for the hint and confirm no skill was created.
