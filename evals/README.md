# Evaluate agent responses

Use Python 3.11+ from the repository root. The runner supports offline plans,
trace collection and replay. Software regression and scientific workflow checks
are separate from agent grading. See [evidence and limitations](../docs/evidence-and-limitations.md).

The original manifests and rubric are frozen. Legacy planning defaults to 57
cases with baseline and the full library. The [versioned definition](benchmarks/phase9-v1.json)
has 68 development cases and ten compound held-out cases. Held-out prompts are
visible to repository authors. Future confirmations need independently sealed cases.
Preserve original prompts, responses and rubric judgments. To replay historical
results, use the source and skill bytes recorded by the report.

## Plan matched comparisons

```text
python scripts/run_agent_evals.py --benchmark evals/benchmarks/phase9-v1.json --case source-grounded-scientific-reasoning-legitimate-v1 --optional-skill source-grounded-scientific-reasoning --trials 3 --seed 17
```

Use real case IDs from the definition. The command plans three conditions:
baseline, core, and core plus the named research skill. Repeat
`--optional-skill` to add other named research skills. `--mode core` and
`--mode core-plus` select single conditions. Omitting the optional selection
preserves baseline versus the complete staged library. Plans are NOT_RUN and
start no model sessions. Three repeated conditions rotate order per case.
The seed controls order. It does not control model sampling.

Freeze prompts, scientific criteria, model and requested effort, tool
permissions, timeouts and resource limits across conditions. Record skill
availability, observed access, trigger relevance and instruction adherence
separately. Grade method choice, invalid designs, pseudoreplication, missing
metadata, unsupported claims and reproducibility with explicit criteria.
Track completion, elapsed time and available token counters separately.
Live execution requires a validated runtime, explicit scope and authorization.

## Progress and interruption

Execution emits JSON progress to stderr at turn boundaries and every ten seconds,
configurable with --progress-interval. It shows completed/remaining, failed and
incomplete turns, current case/condition/trial and elapsed time. Keep progress
away from blinded reviewers. The final report location remains on stdout.

Ctrl+C or timeout requests termination of the owned CLI process with bounded
terminate/kill waits. The current turn is INCOMPLETE and partial streams remain;
later turns remain unrun. Power loss can leave RUNNING in the last checkpoint.
Automatic resume rejects that uncheckpointed state: preserve it, establish that
the old runtime stopped, and start a new experiment rather than risk duplicate work.
Offline tests exercise this behavior; new live-runtime cancellation is NOT_TESTED.
Already consumed requests cannot be promised cost-free or reversible.

For an interrupted compatible live report, retain its exact source, skills,
runtime and dedicated authentication home, then explicitly resume:

```powershell
python scripts/run_agent_evals.py --resume "C:/path/to/interrupted/report.json" --execute --codex-home "C:/path/to/dedicated-codex-home"
```

Resume adopts the frozen selection/model/effort/trials/timeout and checks source,
skills, prompts, runtime executable and existing artifact hashes before another
turn. Incompatible overrides reject without replacing the report. Completed turns
stay; old partial attempts retain distinct IDs and the pre-resume report is saved
with its checksum. Attempt summaries include historical incomplete attempts;
resource accounting marks missing counters as unknown rather than zero. New attempts use fresh workspace,
home and thread IDs. This is batch continuation, never Codex session resume.
Legacy schema-1 evidence cannot resume. FAILED turns do not auto-retry: diagnose
and start a new experiment. Source/runtime changes also require a new experiment.

## Blinded adjudication

Only completed turns with matching prompt/artifact/JSONL evidence can export.
Use the exact skill/benchmark snapshot, new output paths and a private allocation
file outside the reviewer directory:

```powershell
python scripts/grade_agent_evals.py blind --report "C:/path/report.json" --benchmark evals/benchmarks/phase9-v1.json --reviewer-dir "C:/path/reviewer" --private-map "C:/private/allocation.json"
python scripts/grade_agent_evals.py grade --packet "C:/path/reviewer/responses.json" --judgments "C:/path/reviewer/judgments.json" --output "C:/path/frozen-grades.json"
python scripts/grade_agent_evals.py unblind --grades "C:/path/frozen-grades.json" --private-map "C:/private/allocation.json" --output "C:/path/paired-review.json"
```

Packets contain opaque IDs, prompts, unchanged responses and criteria, without
condition/read/usage/runtime metadata. Content can still reveal skill use; this
is metadata blinding, not guaranteed blinding or cryptographic sealing. Keep
allocation private until scientific grading is complete. Record reviewer
visibility, independence, qualifications, actual date and disagreements.

judgments.json supplies each blind_id, reviewer, overall reason, criteria and
critical_failures. Each criterion needs id/status/reason/evidence. PASS/FAIL
require exact response character offsets and quotation. MISSING requires a reason
and review_scope=entire_response, without inventing an absence quotation.
UNRESOLVED stays BLOCKED. Every critical rule needs NOT_OBSERVED, OBSERVED or
UNRESOLVED and a reason; observed failures require quotations. The tool validates
records, not scientific truth. An example evidence entry is
{"start":0,"end":6,"quote":"Source"} only if the response really starts Source.

Complete grading precedes unblinding; packet hashes prevent allocation mixing.
Reports remain provisional pending independent human review. Failed/incomplete
executions remain separate from graded completed answers. Do not add overlapping
test counts or infer effectiveness from one sample, pooled scores or file reads.

## Supported live runtime

Windows retains explicit MXC, strict configuration, read-only workspace, disabled
network, never-approve and the existing isolation probe. No ordinary
windows.require_mxc override or weaker fallback is introduced. Historical live evidence used Codex CLI 0.168.0. Current live compatibility
requires verification.

Official [permissions](https://learn.chatgpt.com/docs/permissions) and
[Windows sandbox](https://learn.chatgpt.com/docs/windows/windows-sandbox) guidance
was consulted November 24, 2026. Linux/WSL use bubblewrap/seccomp. Equivalent
Linux/Codespaces isolation has not been demonstrated here, so live Linux remains
BLOCKED. A container alone does not prove equivalence.

Before enabling Linux, test inside reads; denied outside/home/rubric/auth/socket
reads; denied writes and loopback/external network; absent parent guidance; fresh
sessions; and fail-closed initialization under the actual supported CLI. Do not
change security policies or weaken isolation to make those checks pass.
