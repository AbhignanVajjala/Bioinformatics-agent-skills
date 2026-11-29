"""Verify portable reporting guidance after consolidating the mode policy."""

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from skill_inventory import skill_directories  # noqa: E402


def test_reporting_depth_does_not_change_scientific_gates():
    policy = (ROOT / "docs/architecture.md").read_text(encoding="utf-8")
    assert "without requiring extra artifacts" in policy
    assert "commands, inputs and hashes, versions" in policy
    assert "Replicate minima supply no power guarantee" in policy
    for group in skill_directories(ROOT).values():
        for directory in group:
            body = (directory / "SKILL.md").read_text(encoding="utf-8")
            assert "in the answer" in body and "commands, versions, hashes" in body
            assert "Apply the same\nscientific gates" in body
            assert "QUICK" in body and "FULL" in body
            assert not (directory / "references/modes.md").exists()
