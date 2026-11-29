from pathlib import Path
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_skills as v  # noqa: E402
from skill_inventory import skill_directories  # noqa: E402


def skill(tmp_path, front, body="Instructions"):
    path = tmp_path / "valid-name" / "SKILL.md"
    path.parent.mkdir()
    path.write_text("---\n" + front + "\n---\n" + body)
    return path


@pytest.mark.parametrize(
    "front",
    [
        "name: Wrong\ndescription: test",
        'name: valid-name\ndescription: ""',
        "name: valid-name\ndescription: yes",
        "name: valid-name\ndescription: test\ncompose: [x]",
        "name: valid-name\ndescription: test\nmetadata: {version: 1}",
        "name: valid-name\ndescription: test\nname: other",
        "name: valid-name\ndescription: test\nallowed-tools: [Bash]",
    ],
)
def test_reject_invalid_metadata(tmp_path, front):
    with pytest.raises(ValueError):
        v.parse_skill(skill(tmp_path, front))


def test_valid_metadata(tmp_path):
    assert (
        v.parse_skill(skill(tmp_path, "name: valid-name\ndescription: Test a dataset."))["name"]
        == "valid-name"
    )


def test_missing_link(tmp_path):
    path = skill(tmp_path, "name: valid-name\ndescription: test", "[missing](references/absent.md)")
    assert v.broken_links(path)


def test_repo_structure():
    count, errors = v.validate()
    assert count == 17
    assert {key: len(paths) for key, paths in skill_directories(ROOT).items()} == {
        "core": 7,
        "optional": 9,
        "maintainer": 1,
    }
    assert errors == []


def test_generated_evidence_is_not_repository_documentation(tmp_path):
    folder = tmp_path / "artifacts" / "preserved"
    folder.mkdir(parents=True)
    (folder / "README.md").write_text("[relative link](original-location.md)")
    assert not any("original-location" in error for error in v.validate(tmp_path)[1])
    (tmp_path / "README.md").write_text("[broken](actually-missing.md)")
    assert any("actually-missing" in error for error in v.validate(tmp_path)[1])


def test_trigger_cases_cover_each_skill_without_fabricated_runs():
    import json

    cases = json.loads((ROOT / "evals/cases/triggers.json").read_text())
    cases += json.loads((ROOT / "evals/cases/phase3-triggers.json").read_text())
    names = {p.name for group in skill_directories(ROOT).values() for p in group}
    assert {c["skill"] for c in cases} == names
    assert len({c["id"] for c in cases}) == len(cases)
    for name in names:
        group = [c for c in cases if c["skill"] == name]
        assert sum(c["expected_activation"] is True for c in group) >= 2
        assert sum(c["expected_activation"] is False for c in group) >= 2
        assert all(c["status"] == "NOT_RUN" and c["evidence"] is None for c in group)
