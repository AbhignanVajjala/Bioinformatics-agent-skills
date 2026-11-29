# Architecture and skill catalog

The skill folders hold instructions and local references. The Python package
`src/bioskills/` implements numerical checks, small workflows and one CLI.
`recipes/rnaseq/` contains the separate R implementation. Examples exercise
both kinds of code on synthetic inputs. Shared schemas and templates describe
results and provenance. Tests, evaluation tooling and [multi-step workflow
guides](../workflows/README.md) live in the source repository.

| Source | Discovery | Distribution |
|---|---|---|
| [Seven core skills](../README.md#core-skills) | Project `.agents/skills/` | All three ZIPs |
| `optional-skills/` | Explicit installation of selected folders | All-skills and toolkit ZIPs |
| [Maintainer skill](maintainers/bioinformatics-skill-authoring/SKILL.md) | Explicit installation | All-skills and toolkit ZIPs |

The toolkit ZIP adds installable Python source, R recipes, examples, schemas
and templates. Release assets are generated from the tagged source.
[Installation](../INSTALL.md).

## Optional skills

| Skill | Responsibility |
|---|---|
| [Research specification](../optional-skills/research-specification/SKILL.md) | Define the question, unit, estimand and acceptance gates before analysis. |
| [Research task decomposition](../optional-skills/research-task-decomposition/SKILL.md) | Order tasks by dependencies and set evidence gates and resource limits. |
| [Scientific agent orchestration](../optional-skills/scientific-agent-orchestration/SKILL.md) | Assign ownership and review dependencies across scientific tasks. |
| [Scientific context engineering](../optional-skills/scientific-context-engineering/SKILL.md) | Prepare dataset context, assumptions and handoffs. |
| [Scientific debugging](../optional-skills/scientific-debugging/SKILL.md) | Reproduce failures, preserve evidence and test a valid control. |
| [Scientific prompt engineering](../optional-skills/scientific-prompt-engineering/SKILL.md) | Specify evidence, extraction, abstention and measurable checks. |
| [Source-grounded reasoning](../optional-skills/source-grounded-scientific-reasoning/SKILL.md) | Check claims against sources and identify what stronger conclusions require. |
| [Verification before claims](../optional-skills/verification-before-scientific-claims/SKILL.md) | Audit whether the artifacts and methods support a proposed claim. |
| [Reproducibility audit](../optional-skills/research-reproducibility-audit/SKILL.md) | Reproduce a result from exact inputs in a clean output directory. |

## Reporting depth

Each skill has one workflow with the same scientific gates throughout. For a
bounded inspection (formerly QUICK), report essential checks and blockers in
the answer without requiring extra artifacts. For executed or reproducible
work (formerly FULL), record commands, inputs and hashes, versions, parameters,
exclusions, actual outputs and limitations. Use an explicit handoff when work
spans stages. Preserve input, identity, design and evidence checks at either
depth, including independent replication, confounding, censoring and patient
leakage where applicable. Replicate minima supply no power guarantee.

Record a failed gate with its reason. Missing prerequisites block dependent
analysis. Report computations and assessments that never executed as
`NOT_RUN`. [Evidence and limitations](evidence-and-limitations.md).
