# Implementation status

The 0.3.1 audit reran the pre-refactor, released 0.3.0 and corrected suites
on Windows. They passed 603, 610 and 613 tests respectively, with five skips
and zero failures in each run. Clean source and archive installations, all
17 isolated skill copies, a legacy upgrade rehearsal and the synthetic
matched-assay example were checked. Live agent comparisons remain NOT_RUN.
In a clean Windows environment, Application Control blocked the GLPK and
libSBML DLLs. The corrected validator and both metabolic examples reported
BLOCKED with exit 3. Native metabolic tests passed in the existing test venv
where those libraries loaded.

The 0.3.0 refactor was checked on Windows with Python 3.12.10. The baseline
had **603 passes, five skips and zero failures**. The refactored suite had
**610 passes, the same five skips and zero failures**, with two expected
infeasible-solver warnings in both runs. The skips cover four native R cases
and Windows symlink creation. Native R is covered by the separate CI job.

Skill structure, Ruff, citation schema, archive extraction, checksum checks
and a clean minimal toolkit installation passed. The synthetic metabolic
recipe and pseudobulk preparation executed. The deterministic evaluation
recorded 7 PASS and 5 NOT_RUN. Offline planning recorded nine NOT_RUN turns
across baseline, core and core plus one optional skill.

Current scientific and behavioral evidence is maintained in
[evidence and limitations](evidence-and-limitations.md). Distribution and
compatibility changes are recorded in the [changelog](../CHANGELOG.md).
Earlier implementation records are available in the
[frozen 0.2.7 history](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/blob/021b1a3cfc7f4e8dddccf2a7b5533cef3582052e/docs/implementation-status.md).
