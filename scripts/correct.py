"""Build a bounded local change from a reviewed correction. No network or shell."""

import argparse
import datetime
import difflib
import hashlib
import json
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / ".claude/skills"


def build(name, spec):
    if not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", name):
        raise ValueError("Invalid skill name")
    folder = LIB / name
    files = [folder / "SKILL.md", folder / "CHANGELOG.md", folder / "cases.json"]
    if any(p.resolve() != p or not p.is_file() for p in files):
        raise ValueError("Require three real files in this library")
    if set(spec) != {"before", "after", "reason", "request", "expected"}:
        raise ValueError("Supply before, after, reason, request and expected")
    if any(
        not isinstance(v, str) or not v.strip() or len(v) > 1500 or "\x00" in v
        for v in spec.values()
    ):
        raise ValueError("Use short, nonempty strings")
    old = [p.read_text() for p in files]
    a, b = spec["before"], spec["after"]
    if a == b or old[0].count(a) != 1:
        raise ValueError("Correction must replace one unique passage")
    new = [old[0].replace(a, b)]
    if (
        not new[0].startswith("---\nname: " + name + "\ndescription: ")
        or new[0].count("\n---\n") != 1
    ):
        raise ValueError("Preserve skill identity and frontmatter")
    cases = json.loads(old[2])
    if any(i["request"] == spec["request"] for i in cases):
        raise ValueError("Use a distinct regression case")
    cases.append({k: spec[k] for k in ("request", "expected")})
    new += [
        old[1].rstrip()
        + "\n\n## "
        + str(datetime.date.today())
        + "\n\n"
        + spec["reason"].strip()
        + "\n",
        json.dumps(cases, ensure_ascii=False, indent=2) + "\n",
    ]
    diff = ""
    for p, x, y in zip(files, old, new):
        path = str(p.relative_to(ROOT))
        diff += "".join(
            difflib.unified_diff(
                x.splitlines(True), y.splitlines(True), "a/" + path, "b/" + path
            )
        )
    identity = hashlib.sha256(json.dumps([name, old, new]).encode()).hexdigest()
    return files, old, new, diff, identity


def atomic(path, data):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        f.write(data)
    Path(f.name).replace(path)


def run(name, spec, approved=None):
    files, old, new, diff, identity = build(name, spec)
    if approved is None:
        print(diff + "Review ID " + identity)
        return
    if approved != identity:
        raise ValueError(
            "No matching review. Regenerate the diff and request fresh approval."
        )
    changed = []
    try:
        for p, x, y in zip(files, old, new):
            if p.read_text() != x:
                raise ValueError("Source changed during review")
            atomic(p, y)
            changed.append((p, x, y))
    except BaseException:
        for p, x, y in reversed(changed):
            if p.read_text() == y:
                atomic(p, x)
        raise
    print(
        "Applied locally to "
        + name
        + ". Rerun the regression case and discovery checks."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill")
    parser.add_argument(
        "spec",
        type=Path,
        help="Local JSON file with before, after, reason, request and expected. See the root README.md.",
    )
    parser.add_argument(
        "--approved-id", help="Only after the user approved the exact displayed diff"
    )
    args = parser.parse_args()
    run(args.skill, json.loads(args.spec.read_text()), args.approved_id)
