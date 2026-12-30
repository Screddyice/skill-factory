"""Private Codex recurrence counters. No networking, transcript access or skill writes."""

import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

HOME = Path.home()
STATE = HOME / ".local/state/skill-factory"
DAY = 86400
WINDOW = 30 * DAY
THRESHOLD = 3
EVENTS = ("UserPromptSubmit", "PostToolUse")
TOOL = re.compile(
    r"^(?:mcp__corpus__corpus_search|mcp__codex_apps__smart_agents(?:_recovery)?_+mcp_corpus_corpus_search|corpus_search)$",
    re.IGNORECASE,
)
PRIVATE = re.compile(
    r"\b(?:confidential|regulated|hipaa|health|medical|patient|passwords?|passcode|credentials?|secret|private key|api[ _-]?key|access[ _-]?token|bearer|otp|billing|payment|ssn|therapy|diagnosis|prescription)\b|(?:do not|don.t|never) (?:track|record|log|remember)|\bno (?:tracking|logging|memory)\b",
    re.IGNORECASE,
)
IGNORE = {
    "a",
    "about",
    "actually",
    "after",
    "again",
    "all",
    "also",
    "an",
    "and",
    "any",
    "are",
    "as",
    "ask",
    "at",
    "back",
    "be",
    "before",
    "by",
    "can",
    "could",
    "did",
    "do",
    "does",
    "done",
    "each",
    "every",
    "everything",
    "file",
    "files",
    "for",
    "from",
    "get",
    "give",
    "go",
    "have",
    "help",
    "here",
    "how",
    "i",
    "if",
    "in",
    "into",
    "is",
    "it",
    "its",
    "just",
    "last",
    "like",
    "make",
    "me",
    "my",
    "need",
    "new",
    "next",
    "no",
    "now",
    "of",
    "on",
    "only",
    "or",
    "our",
    "out",
    "please",
    "same",
    "should",
    "so",
    "some",
    "that",
    "the",
    "their",
    "them",
    "then",
    "there",
    "these",
    "they",
    "this",
    "those",
    "through",
    "to",
    "today",
    "too",
    "up",
    "use",
    "using",
    "want",
    "we",
    "what",
    "when",
    "where",
    "which",
    "will",
    "with",
    "would",
    "you",
    "your",
    "ahead",
    "still",
    "sure",
    "anything",
    "keep",
    "really",
    "work",
    "answer",
    "words",
    "output",
    "supplied",
    "example",
    "evidence",
    "external",
    "actions",
    "lookups",
    "delegation",
    "under",
    "edits",
    "once",
    "check",
    "look",
    "take",
    "let",
    "lets",
    "thing",
    "thanks",
}
ALIASES = {}
for group in [
    "draft compose write prepare create generate produce build",
    "convert transform reformat format turn",
    "summarize summarise summary recap condense",
    "weekly week monday tuesday wednesday thursday friday saturday sunday",
    "inspect examine audit investigate analyze analyse review",
    "resolve repair troubleshoot debug fix",
    "problem issue error failure failed failing",
    "synchronize sync syncing",
    "invoice invoices invoicing",
    "receipt receipts",
    "organize organise sort categorize classify group",
    "report reporting reports",
    "table tabular",
    "compare reconcile comparison",
    "release releases releasing",
    "pullrequest prs",
    "client clients customer customers",
    "previous prior earlier",
    "spreadsheet spreadsheets sheet sheets",
    "meeting meetings call calls",
    "extract collect gather",
    "email emails mail",
    "markdown md",
]:
    first, *rest = group.split()
    ALIASES.update({x: first for x in [first] + rest})


def features(text):
    text = re.sub(
        r"```.*?```|https?://\S+|\S+@\S+|\b\w*\d\w*\b",
        " ",
        text.lower(),
        flags=re.DOTALL,
    )
    terms = []
    for word in re.findall(r"\b[a-z]{2,25}\b", text):
        if word in IGNORE:
            continue
        word = ALIASES.get(word, word)
        if (
            len(word) > 4
            and word.endswith("s")
            and not word.endswith(("us", "ss", "is"))
        ):
            word = word[:-1]
        if word not in terms:
            terms.append(word)
        if len(terms) >= 22:
            break
    return terms


def similar(a, b):
    common = len(a & b)
    size = min(len(a), len(b))
    if size < 2:
        return False
    if size == 2:
        return common == 2 and max(len(a), len(b)) <= 5
    return (
        common >= 3 and common / size >= 0.58 and 2 * common / (len(a) + len(b)) >= 0.45
    )


# Screddy creates a new directory for each projectless chat and runs its
# own follow-up/title prompts through the Codex provider.
IDE_INTERNAL = (
    "Predict the next message the user will send in this conversation.",
    "You suggest the single next message the user will send in this coding thread.",
    "You write concise thread titles for coding conversations.",
)


def scope(cwd):
    path = Path(cwd).resolve()
    if path.is_relative_to(HOME / ".screddys-ide/scratch"):
        return "personal"
    try:
        parts = path.relative_to(HOME / "projects").parts
    except ValueError:
        return str(path)
    if not parts:
        return str(path)
    if parts[0].lower() in ("src", "codex-workspaces"):
        return "personal"
    return "/".join(parts[:2])


def lesson_ids(event):
    tool = event.get("tool_name") or event.get("toolName") or ""
    if (
        not TOOL.fullmatch(tool)
        or event.get("error")
        or event.get("is_error")
        or event.get("success") is False
    ):
        return []
    result = event.get("tool_response", event.get("tool_output", event.get("result")))
    if not result:
        return []
    text = json.dumps(result, ensure_ascii=False)
    if re.search(r'"isError":\s*true', text) or PRIVATE.search(text):
        return []
    return list(
        dict.fromkeys(
            re.findall(
                r"#([1-9][0-9]{0,10})\s+\[[a-z_ -]+\s+\d{4}-\d{2}-\d{2}\]",
                text,
                re.IGNORECASE,
            )
        )
    )[:3]


def notice(event, topic, number, days):
    condition = (
        "The current task matches a repeated pattern. For a reusable multi-step task, "
        "include the approval question below in this reply. Skip trivial one-offs. "
        if event == EVENTS[0]
        else "Only suggest a skill if the current issue really recurs. A repeated search result alone is insufficient. "
    )
    return {
        "hookSpecificOutput": {
            "hookEventName": event,
            "additionalContext": (
                f"Private Skill Factory signal. {topic} {number} times over {days} day(s) in a rolling 30-day window. "
                "These are approximate matches. This signal applies to this turn only. "
                + condition
                + "Complete the user request first. Unless an installed skill already covers it, the user opted out, "
                "the work is sensitive or a strict response format is requested, finish with one short question "
                "asking for permission to create a skill for this recurring workflow. For example, "
                "“This pattern has come up several times. Would you like me to create a skill that [specific reusable steps]?” "
                "Mention estimated time saved only if defensible. Never create, edit, register or publish a skill from this signal. "
                "Wait for explicit user approval."
            ),
        }
    }


def handle(event, root=STATE, now=None):
    kind = event.get("hook_event_name")
    if (
        kind not in EVENTS
        or event.get("agent_id")
        or event.get("parent_thread_id")
        or event.get("agent_type") == "subagent"
    ):
        return {}
    cwd = event.get("cwd", "")
    session = event.get("session_id") or event.get("thread_id")
    if not session or not cwd or PRIVATE.search(cwd) or (root / "paused").exists():
        return {}
    prompt = event.get("prompt", "") if kind == EVENTS[0] else ""
    if kind == EVENTS[0]:
        if not isinstance(prompt, str) or len(prompt) > 12000 or PRIVATE.search(prompt):
            return {}
        if prompt.lstrip().startswith(
            IDE_INTERNAL + ("/", "<", "[automated", "[system", "[scheduled")
        ):
            return {}
        terms = features(prompt)
        if len(terms) < 2:
            return {}
        ids = []
    else:
        if PRIVATE.search(json.dumps(event.get("tool_input", {}))):
            return {}
        ids = lesson_ids(event)
        if not ids:
            return {}
    now = int(time.time() if now is None else now)
    if root.is_symlink():
        return {}
    root.mkdir(mode=0o700, exist_ok=True, parents=True)
    path = root / "signals.sqlite3"
    if (
        path.is_symlink()
        or root.stat().st_uid != os.getuid()
        or root.stat().st_mode & 0o077
    ):
        return {}
    db = sqlite3.connect(path, timeout=0.35)
    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS meta(salt BLOB)")
            db.execute(
                "CREATE TABLE IF NOT EXISTS signals(scope TEXT, kind TEXT, event TEXT, stamp INTEGER, marks TEXT, shown INTEGER, PRIMARY KEY(scope,kind,event))"
            )
            db.execute("CREATE INDEX IF NOT EXISTS window_idx ON signals(stamp)")
            db.execute("DELETE FROM signals WHERE stamp<=?", (now - WINDOW,))
            row = db.execute("SELECT salt FROM meta LIMIT 1").fetchone()
            if row:
                salt = row[0]
            else:
                salt = os.urandom(32)
                db.execute("INSERT INTO meta VALUES(?)", (salt,))

            def tag(v):
                return hashlib.blake2b(
                    str(v).encode(), key=salt, digest_size=12
                ).hexdigest()

            area = tag(scope(cwd))

            def key(v):
                return tag(area + "|" + str(v))

            trigger = None
            if kind == EVENTS[0]:
                turn = event.get("turn_id") or event.get("prompt_id") or prompt
                token = key(str(session) + "|" + turn)
                marks = {key(w) for w in terms}
                if db.execute(
                    "SELECT 1 FROM signals WHERE scope=? AND kind='task' AND event=?",
                    (area, token),
                ).fetchone():
                    return {}
                history = db.execute(
                    "SELECT stamp,marks,shown FROM signals WHERE scope=? AND kind='task' ORDER BY stamp DESC LIMIT 3000",
                    (area,),
                )
                hits = [(t, s) for t, v, s in history if similar(marks, set(v.split()))]
                if len(hits) >= THRESHOLD - 1 and not any(s for _, s in hits):
                    trigger = notice(
                        kind,
                        "Similar requests observed",
                        len(hits) + 1,
                        1 + (now - min(t for t, _ in hits)) // DAY,
                    )
                db.execute(
                    "INSERT INTO signals VALUES(?,'task',?,?,?,?)",
                    (area, token, now, " ".join(sorted(marks)), int(bool(trigger))),
                )
            else:
                for lesson in ids:
                    # Count the same lesson at most once per conversation.
                    group = "lesson:" + key(lesson)
                    token = key(str(session))
                    added = db.execute(
                        "INSERT OR IGNORE INTO signals VALUES(?,?,?,?,'',0)",
                        (area, group, token, now),
                    ).rowcount
                    if not added or trigger:
                        continue
                    count, first, shown = db.execute(
                        "SELECT count(*),min(stamp),max(shown) FROM signals WHERE scope=? AND kind=?",
                        (area, group),
                    ).fetchone()
                    if count >= THRESHOLD and not shown:
                        trigger = notice(
                            kind,
                            f"Smart Agents lesson #{lesson} surfaced in separate chats",
                            count,
                            1 + (now - first) // DAY,
                        )
                        db.execute(
                            "UPDATE signals SET shown=1 WHERE scope=? AND kind=? AND event=?",
                            (area, group, token),
                        )
            return trigger or {}
    finally:
        db.close()


def permitted(event, root):
    """Require a private, user-owned exclusion list before processing hook input."""
    path = root / "exclusions.json"
    if root.is_symlink() or path.is_symlink() or not path.is_file():
        return False
    for item in (root, path):
        info = item.stat()
        if info.st_uid != os.getuid() or info.st_mode & 0o077:
            return False
    exclusions = json.loads(path.read_text())
    if not isinstance(exclusions, list):
        return False

    def normalize(value):
        return re.sub(r"[\W_]+", "", value.casefold())

    text = normalize(json.dumps(event, ensure_ascii=False))
    return all(
        isinstance(label, str) and normalize(label) and normalize(label) not in text
        for label in exclusions
    )


def main():
    os.umask(0o077)
    result = {}
    try:
        data = sys.stdin.buffer.read(512001)
        if 0 < len(data) <= 512000:
            event = json.loads(data)
            if permitted(event, STATE):
                result = handle(event)
    # Do not echo private hook input or block the host on invalid events.
    except (
        OSError,
        TypeError,
        ValueError,
        AttributeError,
        RecursionError,
        sqlite3.Error,
    ):
        result = {}
    print(json.dumps(result))


if __name__ == "__main__":
    main()
