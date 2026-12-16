#!/usr/bin/env python3
"""The two writing rules the local CI checks against a base ref.

  no-em-dashes       no em dash in a line this change adds, outside the
                     vendored design skill under .claude/.
  no-ai-attribution  no commit since the base carries generation credit, a
                     session link or an assistant named as co-author.

Each compares the base with the working tree, so committed and uncommitted
changes are both seen. Exit 0 when clean, 1 with one line per finding.

Usage: python3 tools/ci_checks.py <check|all> [--base REF]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(
    subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
)
EM_DASH = "—"

# The design skill is vendored as its authors wrote it.
EM_DASH_EXEMPT = (".claude/",)

ATTRIBUTION = [
    re.compile(r"co-authored-by:.*(claude|anthropic|copilot|chatgpt|openai|gpt-|gemini|cursor)", re.I),
    re.compile(r"claude-session:", re.I),
    re.compile(r"claude\.ai/code", re.I),
    re.compile(r"generated (with|by) \[?(claude|chatgpt|copilot|cursor)", re.I),
    re.compile(r"\U0001F916 generated", re.I),
]


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout


def merge_base(base: str) -> str:
    return git("merge-base", base, "HEAD").strip()


def untracked() -> list[str]:
    return git("ls-files", "--others", "--exclude-standard").splitlines()


def check_no_em_dashes(base: str) -> list[str]:
    findings = []
    current = None
    for line in git("diff", "-U0", "-M", merge_base(base)).splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and current and EM_DASH in line and not current.startswith(EM_DASH_EXEMPT):
            findings.append(f"no-em-dashes: {current}: {line[1:].strip()[:100]}")
    for path in untracked():
        file = ROOT / path
        if path.startswith(EM_DASH_EXEMPT) or not file.is_file() or file.is_symlink():
            continue
        try:
            text = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line in text.splitlines():
            if EM_DASH in line:
                findings.append(f"no-em-dashes: {path}: {line.strip()[:100]}")
    return findings


def check_no_ai_attribution(base: str) -> list[str]:
    findings = []
    log = git("log", "--format=%H%x00%B%x1e", f"{merge_base(base)}..HEAD")
    for record in filter(None, (r.strip() for r in log.split("\x1e"))):
        sha, _, body = record.partition("\x00")
        for pattern in ATTRIBUTION:
            match = pattern.search(body)
            if match:
                findings.append(f"no-ai-attribution: commit {sha[:8]} carries {match.group(0)!r}")
                break
    return findings


CHECKS = {
    "no-em-dashes": check_no_em_dashes,
    "no-ai-attribution": check_no_ai_attribution,
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("check", choices=[*CHECKS, "all"])
    ap.add_argument("--base", default="origin/main")
    args = ap.parse_args()
    names = list(CHECKS) if args.check == "all" else [args.check]
    try:
        merge_base(args.base)
    except subprocess.CalledProcessError:
        print(f"ci-checks: base {args.base!r} not found; fetch it first", file=sys.stderr)
        return 2
    total = 0
    for name in names:
        findings = CHECKS[name](args.base)
        for finding in findings:
            print(finding)
        print(f"# {name}: {len(findings)} finding(s)", file=sys.stderr)
        total += len(findings)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
