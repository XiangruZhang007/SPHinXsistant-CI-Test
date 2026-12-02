# Step 98.5 — Local Verification

**PASS — local controlled verification. BLOCKED — scientific admission and production migration. NOT EXECUTED — real Hosted execution.**

## Commands and counts

Interpreter: `tools/treesitter-chunker/.venv/bin/python`, existing isolated environment, Python 3.12.3/aarch64. No dependencies or other workspaces were changed. Runs set `PYTHONHASHSEED=0`, `PYTHONDONTWRITEBYTECODE=1`, `-B`; the runner removes inherited token/private-key environment entries and uses fixture credentials and `/tmp`.

```bash
PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 tools/treesitter-chunker/.venv/bin/python -B private-evidence/implementation98_5/run_regression_final.py
PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 tools/treesitter-chunker/.venv/bin/python -B private-evidence/implementation98_5/test_source_review.py
PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 tools/treesitter-chunker/.venv/bin/python -B private-evidence/implementation98_5/evaluate_proposal.py
PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 tools/treesitter-chunker/.venv/bin/python -B private-evidence/implementation98_5/bindings.py
```

Evidence writers use exclusive file creation. For repeat execution, preserve their existing results and choose a new output directory/file; do not overwrite sealed outputs.

| Verification | Result | Count / limits |
|---|---|---|
| Final integrated regression | PASS | 358 cases, 0 failures, 0 errors, 0 skipped; 365.039 s |
| Focused approved-change suite | PASS | 127 cases, subset of integrated run |
| Strengthened Writer-selector/recovery focused rerun | PASS | 15 cases, subset of integrated run |
| Sealed upstream source / extracted AST checks | PASS | 6 distinct checks, separate from regression |
| Original Artifact / V3 report reproduction | PASS | 3,666 sealed members, exact original observations and decision |
| Partial inactive reference proposal | PASS reproduction / FAIL proposed admission | Six substitutions; three deferred; all official populations unchanged |
| Frozen runtime and binding calculation | PASS | Four scientific components unchanged; admission/lifecycle identities change |
| Source syntax / YAML / shell syntax / whitespace / preservation | PASS | Closure details in closure.json |
| Real Hosted token/Artifact/new scientific construction/remote publication/Parent/host deployment | NOT EXECUTED | Controlled model success is not Hosted or scientific acceptance |

Do not sum the 127 and 15 focused cases into the 358 integrated cases. The six separate source checks use distinct extracted-source assertions. The integrated run contains the prior V3 wrapper scenario as a separate test ID; nested helper invocations and subTest variants are not counted as extra cases. Exact loaded test IDs are recorded in closure.json and checked for duplicates.

The first focus run was FAIL (112 cases, 2 failures and 13 fixture errors): old mocks omitted the new ordinary identity response, newly required transaction locator fields and supplementary observations, and expected previous blocked behavior. Its successor had one workflow artifact-path fixture mismatch. All logs remain. The first full run was FAIL (358 cases, 1 obsolete completion-timeout expected-status assertion); all other 357 passed. The assertion was updated to require `PARENT_ADVANCED` plus exact reconciliation marker while retaining its three-PATCH bound. Final full regression passes on the resulting runtime and updated fixtures. No production gate was relaxed to repair a test.

## Exact required cases

| Required case | Result / evidence |
|---|---|
| No Administration settings query, actual immutable publication | PASS — ordinary identity model plus actual packaging/digests/download bodies; forbidden setting query never called |
| Mutable/missing immutable; wrong Release ID/tag/inventory/asset ID/hash/size/source/body | PASS — negative subTest variants in test_step985_reliability |
| Publication failure → zero Parent initialization/advancement | PASS — coordinator stops before protocol/advance; no activation route invoked |
| Bounded read success/exhaustion, permission/integrity non-retry | PASS — exact call bounds; typed sanitized context; fresh partial-download staging |
| Lost publication response → exact success; zero repeated mutations | PASS — one POST, three uploads, one PATCH; reconciliation only reads |
| Stale Parent after publication; existing matching/conflicting Release | PASS — blocked; no overwrite/adoption |
| Lost completion response → exact success; no replay | PASS — real controlled audit protocol/data model, three total protocol PATCH writes; same-call marker |
| Incomplete completion / wrong Registry / previous head / original claim | PASS — STATE_UNCERTAIN, one complete invocation |
| Completed audit + failed original Writer job | PASS — real completed controlled audit/data state; actual production selector rejects DERIVED_WRITER_NOT_COMPLETED |
| Locator before first audit initialization; missing first receipt | PASS — initialization never called on initial write failure |
| Optional publication/phase/final result receipt failure after success | PASS — success retained, explicit false receipt flag |
| Failed selection → no activation; stage/rollback safeguards | PASS — production selection adapter boundary plus existing controlled driver tests |
| Two-generation reuse, NO_UPDATE, QUALITY_REJECTED | PASS — original integration models retained; real coordinator, V3 decisions, Artifact bytes and audit/readback boundaries |
| Scientific diagnostic does not change rejection/populations | PASS — deterministic supplementary categories, decision equality and original Hosted reproduction |

Scientific/authority/construction/application-process fixture boundaries are named in the test docstrings. Local models exercise real full-byte archive checks, coordinator, P8, scientific decision routines, audit protocol, Registry lineage and next-generation selection where documented; they do not prove a real scientifically accepted new Candidate or a working host deployment.

## Existing regression coverage

- `test_step985_reliability`
- `test_step98_e2e_audit`
- `test_step98_reader_credentials`
- `test_private_release_transport`
- `test_notices_delivery.NoticesDeliveryTests`
- `test_automatic_writer`
- `test_automatic_lifecycle`
- `test_automatic_transport`
- `test_step97_receipts`
- `test_step97_limits`
- `test_quality_admission_v3`
- `test_step978_maintenance.AccountingTests`
- `test_automatic_native_candidate`
- `test_automatic_quality_admission`
- `test_scheduled_construction`
- `test_native_v3_authority`
- `test_parent_authority_git_audit`
- `test_parent_authority_github_transport`
- `test_parent_authority_writer_workflow`
- `test_runtime_ruleset_observation`

The unrelated maintenance authorization cases are excluded; only its existing AccountingTests run, with its source unchanged. No unrelated authorization pins were edited. Frozen native/genuine packages, scheduled construction, R2 replay, Notices, private transport, limits, original Writer success, audit/Git transport and governance observations retain their existing checks.

## Offline reference results

Original full-population V3: combined 53/84 @5, 56/84 @10, unknown 9; docs 33/40 at both cutoffs, unknown 7; new/Root losses combined 6/8 and docs 6/6; four unchanged rejection reasons. Inactive partial proposal: combined 56/84,59/84, unknown 3; docs 37/40,38/40, unknown 2; losses combined 4/5 and docs 3/2; three rejection reasons remain. Critical failures remain zero; inherited critical retrieval incompleteness remains. All thresholds and original scores/ranks/rows remain fixed.

DOC-Q08, DOC-Q28 and C-23 are deliberately not substituted without native-install proof. Six prepared judgments and the revision-specific reference interface still need explicit review. The original Candidate remains BLOCKED, never admitted or activated. Full details, original references and exact source evidence are in STEP98_5_REFERENCE_REQUALIFICATION_PROPOSAL.md and reference-evaluation.json.

## Preservation, binding and stop state

PASS — final closure checks archive+manifest, 961 pre-existing paths, exact authorized changes, prior reports/evidence/checkpoints and unchanged branch/HEAD. The 18-file candidate source/review inventory excludes private-evidence archives and unrelated historical artifacts. See STEP98_5_IMPLEMENTATION_REPORT.md for full execution/component identities, old-policy rejection, scope/Genesis mismatch, manual read-only reconciliation and explicit next approvals.

No network operation was performed in this step. Captured deployment/Registry facts are labeled as captured, not current live observations. Remote changes, workflow executions, reference activation, Code Freeze and deployment remain NOT EXECUTED. Work stops locally.
