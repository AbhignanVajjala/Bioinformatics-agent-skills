# Author and maintain a skill

Start with the [skill-authoring skill](maintainers/bioinformatics-skill-authoring/SKILL.md).
Place domain workflows under `.agents/skills/`, research instruction skills
under `optional-skills/`, and contributor-only instructions under
`docs/maintainers/`. Keep the folder name equal to the YAML `name`. Write a
description that identifies the scientific task, inputs and scope. Link to
local references for method decisions, input contracts and troubleshooting.

Use an established method with explicit assumptions. Record what triggers the
skill and what an invalid in-scope request should refuse. Test a small valid
input, a scientifically invalid input and a malformed input. Keep fixtures
synthetic or document redistributable data and its provenance. Add focused
test evidence before extending scientific claims.

From an activated development venv at the repository root:

```text
python -m pip install -e '.[dev,examples]'
python -m pytest -q
ruff check .
ruff format --check .
python scripts/validate_skills.py
python scripts/package_skills.py
```

Use a new output path to regenerate archives from changed sources. The
packager checks exact extraction, deterministic content and local references.
When adding, moving or renaming a skill, update the relevant inventory or
benchmark coverage deliberately. The current inventory defines the released
seven core, nine optional and one maintainer skill counts.
Test affected workflow examples separately. See the [evaluation guide](../evals/README.md)
for benchmark changes and the [contribution policy](../.github/CONTRIBUTING.md)
for review and attribution.
