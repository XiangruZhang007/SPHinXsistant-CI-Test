# Step 98.5 — Consolidated Minimal Implementation

**PASS — authorized local implementation and verification. BLOCKED — production activation and original Candidate admission.**

Work is confined to `/home/zhang/Projects/SPHinX_AI_Assistant_ci_scheduled_repair`. Branch remains `ci-v2-proposals/step97-writer-diagnostics-daily-limit8`, HEAD `145c46fa681073a3aeccb560d96140e3b502ace5`; no commit, reset, restore or remote mutation was performed. Previously dirty Step 98 source and tests remain included. The unrelated `test_step978_maintenance.py` is unchanged and excluded from the proposed patch.

## Preservation

PASS — a new pre-implementation checkpoint was created before runtime edits: `review/checkpoints/step98_5-preimplementation-20261202-103801/`. All 438 snapshot members were verified against its manifest and archive. Archive SHA-256: `247919b6ddfacfb68dbd5df5be86f4229963d2fbc59bfde2b442054c5c2ad79b`. The prior checkpoint, all earlier Step 98 reports and sealed evidence are preserved. Final checks compare 961 pre-existing files; exactly 11 authorized implementation/test files differ, zero are missing and zero unrelated changes are introduced. Existing `src/automatic_lifecycle_policy.py` edits predate this step and are preserved byte-for-byte from that checkpoint.

## Implemented publication behavior

PASS — Publication Alternative C removes only the Native automatic path's mandatory `GET /repos/{owner}/{repo}/immutable-releases`. It adds an ordinary repository-identity read, without any permission, Secret or App change. Historical transport and publication record formats remain unchanged. The existing scientifically eligible `APPROVED_AUTOMATIC_CANDIDATE_V1` manifest is retained; the Release title/body now explicitly distinguish Candidate publication from completed Parent admission or deployment.

The original genuine producer/Artifact, policy/Parent revalidation, science/P8, Notices/license, packaging and source checks remain mandatory. Draft and final Release IDs and asset IDs must be positive genuine integers. Final reads require the exact known Release ID, final tag, source commit, the three exact asset names and their uploaded IDs, actual `draft:false` and `immutable:true`, expected size/digest metadata and full downloaded body verification. The tag must point directly to the intended source commit. Mutable/missing immutability, incorrect IDs/tag/inventory/hash/size/source/bytes remain blocking. A publication failure never reaches transaction creation or activation. A visible unadmitted Release may remain; no delete, overwrite or mutation replay is introduced.

## Implemented bounded recovery

PASS — selected reads use two attempts total with one 0.1-second delay: publication metadata/identity reads, complete Release asset downloads, and exact completion reconciliation reads. Typed timeouts, connection failures, incomplete HTTP reads, and HTTP 408/500/502/503/504 are the only retry classes. Sanitized existing transport exceptions are examined through typed transport context, without reading/logging response bodies. Permission failures, HTTP 401/403/404/409/422/429, integrity/scientific errors and conflicts do not become transient success. Existing per-transport request ceilings, authentication, timeouts and phase guards are unchanged. Each download attempt uses a new temporary file and still performs full original byte/size/hash checks.

Publication reconciliation runs at most once in the same live invocation after a transient publication/verification response loss. It requires the already known positive Release ID and all three known uploaded IDs, the in-memory expected manifests, fresh unchanged policy/Parent authority and a guard that the Parent transaction has not started. It repeats only final reads and returns the original binding shape on exact proof. It never repeats draft POST, asset upload or publish PATCH. Each selected read inside the one reconciliation remains bounded; there is no enclosing lifecycle retry. Failed reconciliation retains finite observed IDs/state in `publication-state.json` and blocks.

Completion reconciliation likewise runs at most once in the same invocation, only after this call attempted completion. It verifies exact current/data SHA, previous data head, complete Registry and lineage bytes, expected consumed audit commit, strict three-event bound audit history, original transaction/request binding, original in-memory claim nonce and exact completion receipt digest, then revalidates context and current head. No reserve/consume/append/complete replay or phase reopening occurs. A response loss after a proven completed write may return `PARENT_ADVANCED` with `SAME_INVOCATION_EXACT_READBACK`. Incomplete/mismatched Registry, parent or claim stays `STATE_UNCERTAIN` with retry false.

PASS — the production selector still requires the original `automatic-parent-writer` job to be completed successfully. A completed controlled audit/data transition combined with a failed Writer job is rejected by the actual production selector. This change cannot adopt an old failed job.

## Diagnostic reliability and interfaces

PASS — `transaction-state.json` is written before the first audit initialization. It contains only verified subject/repository/policy/source/producer identities, transaction/ref/Genesis/request bindings, previous data head, Registry/entry hashes and Release ID. Initial locator write failure blocks before audit initialization. Later phase writes are diagnostic; failures do not override proven advancement and return `transaction_receipt_written:false`. Publication receipt failure is exposed as `publication_receipt_written:false`; optional CLI final-result receipt failure after `PARENT_ADVANCED` returns `receipt_written:false`. Verification errors remain blocking. Receipt errors never serialize raw exception, credential or API-body text. The existing workflow artifact step adds only the transaction receipt path, preserving its existing paths, retention and permissions.

`quality_admission.attribution` is a supplementary pure diagnostic function. Native V3 builds write a sibling `scientific-diagnostics.json` outside the sealed run and expose `scientific_diagnostics_written`. It distinguishes resolved-reference regression, unresolved reference/mapping, inherited resolved misses, critical failures/debt and common-resolved cohorts. Official populations, critical safeguards, floors, budgets and V3 acceptance code/report schema are unchanged. Unknowns remain in official denominators. Historical report recomputation and readers remain unchanged; the original report is reproduced exactly.

## Reference preparation

PASS — [separate reference report](STEP98_5_REFERENCE_REQUALIFICATION_PROPOSAL.md) and two inactive JSON review artifacts preserve all nine original questions/references and exact revision/source evidence. Six references were evaluated offline under their exact version-specific scope. DOC-Q08, DOC-Q28 and C-23 native-install replacements remain BLOCKED pending executable installation evidence; their original predicates remain unresolved in the experiment. No runtime version-dispatch framework or reference activation was implemented.

The original Hosted Candidate `sha256-3ae208522d2df62af7ac25cf63cf31b61f8a4d15f6e95d79bc95e87bffbd1799` remains rejected and unadmitted. The partial proposal also rejects: combined 56/84 @5 and 59/84 @10, documentation 37/40 and 38/40; uncertainty and loss budgets still fail. Original results remain 53/84,56/84 and 33/40,33/40. B-14 remains a measured rank 9→16 regression. No frozen R2, Corpus/chunking/Q1, question population or threshold change was made.

## Binding impact

All full local values and reproducible calculation are in `private-evidence/implementation98_5/binding-impact.json` and `bindings.py`. Baseline execution contracts are recalculated from checkpoint source. Baseline scientific components use the preserved prior sealed binding report; current components and frozen runtime are recalculated locally.

| Identity | Pre-step local | Resulting local |
|---|---|---|
| native | `0fa10d0b31be5453b3c3b509ef70d50e34917fc025ad0e193f57ff719ffe0e4e` | `3009c5887a97994471713e1498041e4ea256ea3a75da1065f0e9b64c191dd6d2` |
| genuine | `ce79bcd532a63da4b7566126ddb09f0e1ef96a214ea82662943e11b1d9f5206e` | `013fd5fe73b6ce09a555d835f51454cdbf97e080d499f814923ede1d64bd2e84` |
| controlled_v1 | `a73731a8920e353e4f81138c461e182e9d2787f882f98b6a8d2a36e6f6e34bb1` | `a73731a8920e353e4f81138c461e182e9d2787f882f98b6a8d2a36e6f6e34bb1` |
| automatic_v1 | `d9e2f42d8b866678fb47c23c8c88b056513c8b2b6da0ed693405b7c0e5b8ac5f` | `f78ed1e640ab292ddc6455784a959753f8303d344d6e6f0954e24a876a76b718` |
| automatic_v2 | `d9e2f42d8b866678fb47c23c8c88b056513c8b2b6da0ed693405b7c0e5b8ac5f` | `f78ed1e640ab292ddc6455784a959753f8303d344d6e6f0954e24a876a76b718` |

Genuine changes because its closure includes the entire workflow. Controlled V1 is unchanged; legacy automatic V1/V2 closures change, so this is not universal historical execution-pin compatibility. Historical bytes/formats/readers are preserved, but replay under an incompatible execution pin remains blocked.

| Component | Resulting SHA-256 | Impact |
|---|---|---|
| admission | `40154fecc893a8b18333f37b39bf23ebb096b522964e694c536c6c6532c2f577` | CHANGED |
| benchmark | `bac0b31b74410eaff00246e628187ee07c4aaefb8747ad076f090393b71d1ab7` | UNCHANGED |
| construction | `7f66fe80e92d7263d5147d4fea551855184af75829f5b62993eb162acceb0cd8` | UNCHANGED |
| evaluation | `587a6e4ff88bad6a9f15471b237d2fb9267c6f42b596bcfb6412c23a744576ff` | UNCHANGED |
| lifecycle | `3009c5887a97994471713e1498041e4ea256ea3a75da1065f0e9b64c191dd6d2` | CHANGED |
| retrieval | `1b21c01ef077549c60ba17109cc9381d1172b6e483c707c146cb7d80bcaa3f6d` | UNCHANGED |

The admission component identity changes because the diagnostic function resides in the admission module, even though its decision algorithm is unchanged. Frozen P2/P3/P4.1/R2 and construction/retrieval/benchmark/evaluation identities are unchanged; local frozen-runtime validation passes.

BLOCKED — the captured active deployment still pins old Native `e083344dd75ea0967e69f0dff86c3f074cd2d104b9103582ea82a4b0a7fb2b8d` and old source `b34c1c43f5d10b61201df9c7cb7893d11ee0f637`. Its raw SHA-256 remains `d2e8006dd0527e2dbe178316afaa70c89d6ed66d93a3c34f781fb4d246f1cedb`. These are preserved captured inputs, not a new live remote observation. The unchanged active policy raw SHA-256 is `429aaf19d61ce301e0b6cbbae3134f036634a7c54ba3ff184d709d66f11948fb`; loading it against this source rejects with `AUTOMATIC_POLICY_DEPLOYMENT_MISMATCH`.

Old policy scope: `7b055a01e4436e1aa59a7d6fabab30954a8cad4acc28942c895244269f0b40fd`. Updating only implementation/component pins in memory gives hypothetical scope `c31d2a6b7e54e21585ee50f538b68bc32647bad483693b950495422ab0863865` and fails the old captured Genesis with `DERIVED_GENESIS_MISMATCH`. This is a compatibility calculation, not an activation packet. Registry v3 `refs/heads/ci-v2-authority-audit/derived-parent-state-v3` and Genesis `b79ae9c8783c07bd65ce9edd79f9d2b6d13c8da4` are unchanged. No future protected merge SHA is invented. Expiry remains 2026-12-09T00:00:00Z, generation limit 8 and commit limit 256.

## Manual reconciliation and availability

For an uncertain operation, stop writes and preserve the original receipts, run/attempt identity, Release/tag/asset IDs and exact expected hashes. Use ordinary authenticated read-only access to check the exact repository and Release; download and verify all asset bodies, science, Notices and tag/source binding. Separately inspect the transaction ref from the pre-audit locator, its exact request/claim/events/receipt, and the precise previous/current data heads with Registry and lineage bytes. Check the original Writer job conclusion and current policy/implementation authorization. A publication alone is never Parent completion. An audit completion alone cannot waive a failed original Writer job.

If any observation conflicts, is partial or cannot be proven, retain `STATE_UNCERTAIN`/blocked evidence for explicit review. Do not redispatch writes, reset refs, delete Releases, transfer claims or edit protocol phase fields. Same-invocation reconciliation above is unavailable after process exit. Any subsequent immutable orphan adoption, incomplete transaction repair or binding migration requires a separately reviewed, explicitly approved procedure; it is not implemented here.

Existing selection/stage-before-activation safeguards are unchanged: failed selection never calls activation; modeled driver failure retains the previous modeled active Corpus. Previously verified local Corpus bytes are preserved. Actual host/server availability, genuine GitHub token behavior and real deployment are NOT EXECUTED and are not claimed.

## Verification and review inventory

PASS — final integrated regression: 358 unittest cases, zero failures/errors/skips, 365.039 seconds. Six separate sealed-source/AST checks pass. The 127-case focused run and 15-case focused rerun overlap the integrated suite and are not added to its count. The first 358-case run had one obsolete expected-status assertion; its log is retained, the assertion now requires exact read reconciliation and still verifies exactly three protocol PATCH writes. See [local verification](STEP98_5_LOCAL_VERIFICATION.md).

Proposed consolidated runtime/test source inventory (13 files; preserves pre-existing Step 98 changes):

- `.github/workflows/upstream_refresh.yml`
- `scripts/automatic_lifecycle.py`
- `src/automatic_lifecycle.py`
- `src/automatic_lifecycle_policy.py`
- `src/automatic_release.py`
- `src/derived_parent_registry.py`
- `src/quality_admission.py`
- `tests/test_automatic_lifecycle.py`
- `tests/test_automatic_transport.py`
- `tests/test_step97_limits.py`
- `tests/test_step98_e2e_audit.py`
- `tests/test_step98_reader_credentials.py`
- `tests/test_step985_reliability.py`

Two additional inactive proposal files under `review/step98_5/` and the three Step 98.5 reports complete the 18-file review inventory. `private-evidence/implementation98_5/source.patch` contains only those 18 files, relative to HEAD; archives, old evidence, unrelated tests and other historical artifacts are excluded. `source-inventory.json` binds paths, sizes and hashes; `closure.json` seals the final evidence/report/source inventory. No Git index was modified.

## Remaining blockers and next decisions

- BLOCKED: original Candidate scientific rejection; six proposed reference judgments unapproved, three native-install references unresolved, and a minimal version-selection interface pending review.
- BLOCKED: old deployment, execution/component pins, policy scope and existing Genesis are incompatible with this repaired source. A later binding migration must use an actual protected merge and separately approved policy/Genesis strategy; no existing Registry is overwritten here.
- NOT EXECUTED: real Hosted scheduled/manual run, App issuance, publication, Parent advancement, activation and service availability verification. Daily cron remains `17 6 * * *` (06:17 UTC); this code does not guarantee GitHub starts or succeeds on any particular day. Native v3 authority remains schedule-only; the previous manual contract mismatch is not converted into a supported Native manual route.
- NOT EXECUTED: push, remote PR creation/merge, dispatch/rerun, Variables/Secrets/App permission changes, Release publication, remote Registry/Genesis mutation, Code Freeze or deployment.

Cross-process adoption, ownership transfer, automatic reserved/consumed resumption, incomplete historical completion, historical Parent write fallback, reset/force update, protected-state rollback and general recovery infrastructure remain deliberately excluded. CI V2-Lite, Expert Skill, Gradio implementation and other workspaces were not modified.

STOP — local implementation, reference preparation, verification and reporting are complete. Await separate explicit approval for reference activation, Code Freeze and deployment-binding migration.
