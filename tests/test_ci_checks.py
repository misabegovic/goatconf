"""tools/ci_checks.py, run for real in a throwaway repository with a base branch."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "ci_checks.py"
DASH = "—"


def sh(repo, *args):
    return subprocess.run(args, cwd=repo, capture_output=True, text=True, check=True).stdout


def commit(repo, message="change"):
    sh(repo, "git", "add", "-A")
    sh(repo, "git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", message)


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "tools").mkdir()
    shutil.copy(SCRIPT, tmp_path / "tools" / "ci_checks.py")
    (tmp_path / "social").mkdir()
    (tmp_path / "social" / "page.md").write_text("# Posts\nOld line " + DASH + " kept.\n")
    sh(tmp_path, "git", "init", "-q", "-b", "main")
    commit(tmp_path, "base")
    sh(tmp_path, "git", "checkout", "-q", "-b", "work")
    return tmp_path


def run(repo, check, base="main"):
    return subprocess.run(
        [sys.executable, "tools/ci_checks.py", check, "--base", base],
        cwd=repo, capture_output=True, text=True,
    )


def test_clean_branch_passes_every_check(repo):
    assert run(repo, "all").returncode == 0


def test_an_added_em_dash_fails(repo):
    page = repo / "social" / "page.md"
    page.write_text(page.read_text() + "New line " + DASH + " not allowed.\n")
    commit(repo)
    r = run(repo, "no-em-dashes")
    assert r.returncode == 1 and "social/page.md" in r.stdout and "Old line" not in r.stdout


def test_an_em_dash_in_a_new_untracked_file_fails(repo):
    (repo / "social" / "draft.md").write_text("A draft " + DASH + " here.\n")
    assert run(repo, "no-em-dashes").returncode == 1


def test_em_dashes_in_the_vendored_design_skill_pass(repo):
    (repo / ".claude" / "skills").mkdir(parents=True)
    (repo / ".claude" / "skills" / "SKILL.md").write_text("as its authors wrote it " + DASH + " kept\n")
    commit(repo)
    assert run(repo, "no-em-dashes").returncode == 0


def test_a_moved_file_is_not_read_as_new(repo):
    sh(repo, "git", "mv", "social/page.md", "social/moved.md")
    commit(repo)
    assert run(repo, "no-em-dashes").returncode == 0


@pytest.mark.parametrize("trailer", [
    "Co-Authored-By: Claude <noreply@anthropic.com>",
    "Claude-Session: https://claude.ai/code/session_x",
    "\U0001F916 Generated with [Claude Code](https://claude.com/claude-code)",
])
def test_ai_attribution_in_a_commit_fails(repo, trailer):
    (repo / "social" / "x.md").write_text("x\n")
    commit(repo, "A change\n\n" + trailer)
    r = run(repo, "no-ai-attribution")
    assert r.returncode == 1 and "no-ai-attribution" in r.stdout


def test_a_human_co_author_passes(repo):
    (repo / "social" / "x.md").write_text("x\n")
    commit(repo, "A change\n\nCo-Authored-By: A Person <a@example.com>")
    assert run(repo, "no-ai-attribution").returncode == 0


def test_an_unknown_base_is_refused_by_name(repo):
    r = run(repo, "all", base="nope")
    assert r.returncode == 2 and "not found" in r.stderr
