# Evidence and limitations

The collection is experimental. Evidence below describes the software and
inputs that were actually tested. Independent methodological and biological
review, clinical validation and generalizable estimates of agent performance
remain pending.

## Executable software and scientific scope

- **Unit and regression tests** verify input parsing, configuration, scientific
  rejection conditions, numerical outputs and provenance contracts. They
  include confounding, pseudoreplication, leakage and ambiguous mapping controls.
- **Integration and installation tests** exercise the validator CLI, archive
  extraction and installed modules on Windows and Linux. These tests run
  independently of model behavior.
- **Scientific workflow tests** use synthetic positive and negative inputs.
  The pinned R job at [0.2.7](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/actions/runs/45441583237)
  passed 18 original and 125 extended R checks and nine Python integration
  tests. DESeq2 and edgeR both preserved 600 leading-zero filtering IDs and
  recovered all 50 planted signals in a 12-donor pseudobulk fixture. Each
  selected one additional nonplanted gene. Independent Fisher and BH results
  agreed in that fixture. This was manually constructed executable
  interoperability. [Native pipeline](../examples/pseudobulk-to-enrichment/run.py).
- The 0.2.7 [offline run](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/actions/runs/45441583333)
  recorded 600 Python passes, eight platform or native-R skips and deterministic
  cases at 7 PASS / 5 NOT_RUN. Native GLPK examples passed in the hosted
  Windows and Linux installs. An earlier local Windows session had 11 failures
  and 14 errors due to unavailable solver support. Later local GLPK checks passed.
- The scientific examples evaluate bounded capabilities. FBA outputs are
  conditional predictions. The cross-view baseline estimates descriptive
  matched-feature associations. ORA tests a declared gene universe and
  adjustment family. Binary signatures indicate candidate formats. Sample
  labels and count values need upstream provenance. Public metadata tests
  primarily mock network responses. A previous separately logged live
  metadata check covered specific provider/accession pairs.

Preserved [maintainer reproductions](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/tree/021b1a3cfc7f4e8dddccf2a7b5533cef3582052e/docs/maintainer-reviews)
record corrected and earlier unfavorable results, including two filtering-ID
failures in the predecessor of the pseudobulk fixture.

## Agent behavior

| Experiment | Recorded outcomes | Method and limits |
|---|---|---|
| [Ten-turn pilot](../evals/reports/agent-benchmark-summary.md) | All ten completed. Provisional **0 PASS / 4 FAIL / 6 BLOCKED**. | Five identical prompt pairs with baseline and staged skills. Both enrichment answers omitted required multiplicity control. Both survival answers missed required estimand, censoring and diagnostics criteria. Six trigger judgments were blocked by unverified invocation or non-invocation. Four matching literal file reads across three turns establish observed access. |
| [Forty-turn instruction audit](../evals/reports/behavioral-audit-2026-11-24.json) | All forty completed. Provisional **16/20 full passes baseline and 18/20 skill-enabled**. The remaining four and two were incomplete. No frozen-rubric critical failures were observed. | Twenty paired prompts across ten research instruction skills at revision `98a9456`. The separate unblinded AI-assisted review used frozen criteria and verified artifacts. Nineteen of twenty enabled turns read their target skill. The original runner left scientific assessment NOT_RUN and activation UNOBSERVABLE. The resolved model and reasoning effort are unknown. |

These experiments used different cases, criteria and skill snapshots. Each
had one answer per condition and case. Neither can estimate a causal or
general performance benefit. Recorded file reads establish access and do not
measure how the instructions affected an answer. Both reviews await independent
human adjudication. [Pilot provenance](../evals/reports/agent-benchmark-provenance.md)
and [audit provenance](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/blob/021b1a3cfc7f4e8dddccf2a7b5533cef3582052e/docs/maintainer-reviews/2026-11-24-instruction-behavioral-review.md).

The versioned benchmark supports repeated, matched trials and blinded
criterion review before revealing allocation. Its development and held-out
scenarios remain unexecuted. The current Linux/Codespaces live runtime remains
blocked pending equivalent isolation verification. [Evaluation guide](../evals/README.md).

Abhignan Vajjala initiated and maintains the project. Substantial AI assistance,
including OpenAI Codex, contributed to code, documentation and automated
verification. [Attribution record](https://github.com/AbhignanVajjala/Bioinformatics-agent-skills/blob/021b1a3cfc7f4e8dddccf2a7b5533cef3582052e/docs/development-and-ai-assistance.md).
