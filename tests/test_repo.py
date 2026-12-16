"""What must stay true of the repository's own setup."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_settings_carry_no_machine_paths():
    text = (ROOT / ".claude" / "settings.json").read_text()
    json.loads(text)
    assert "/home/" not in text and "/Users/" not in text, "settings.json must stay portable"


def test_every_skill_has_its_protocol():
    skills = [d for d in (ROOT / ".claude" / "skills").iterdir() if d.is_dir()]
    assert skills
    missing = [d.name for d in skills if not (d / "SKILL.md").exists()]
    assert not missing, missing


def test_the_social_journal_has_its_calendar_and_every_page_it_links():
    social = ROOT / "social"
    calendar = (social / "README.md").read_text(encoding="utf-8")
    assert "## The calendar" in calendar
    for page in ("2026-oct-dec.md", "2027-jan-mar.md", "2027-apr-jun.md"):
        assert f"]({page})" in calendar and (social / page).exists(), page
