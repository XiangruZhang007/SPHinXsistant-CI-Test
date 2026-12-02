# Step 98.6 — Final Scientific Requalification Review

**PASS — scientific source review and full-population offline reproduction. FAIL — final draft Candidate decision under unchanged budgets. BLOCKED — reference activation and Candidate admission.**

## Preserved subject and verification basis

Workspace: `/home/zhang/Projects/SPHinX_AI_Assistant_ci_scheduled_repair`. Runtime, tests, active references, policies, historical reports and checkpoints remain byte-identical to completed Step 98.5. Its 358-case regression and six bounded source checks are reused after hash verification; they were not rerun. This phase adds only review evidence, inactive proposal artifacts and the two requested reports.

The subject remains Hosted run `46793348942`, Artifact `15563521791`, Candidate `sha256-3ae208522d2df62af7ac25cf63cf31b61f8a4d15f6e95d79bc95e87bffbd1799`. Original Artifact ZIP SHA-256 is `e1e30d75dd549175af08275b6071437c02edd8ef0548062dd173266d68658357`; Root/Parent Corpus `280c1577e2821584e72219324513a7e290b53b0022f913f71545a3d40d45fe83`, Candidate Corpus `0d43b09e68e833021e7561ed60735469f0df6f8771342aa97b53ecc2f09f7b66`. Original Root and Parent Corpus bytes and rows coincide and remain fixed.

SPHinXsim base `c4a98ca45496c5d617379f7c08d5053d49d6e20b`, target `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`. Read-only GitHub discovery found the actual pyproject, CMake files, presets and CI workflow at each exact revision; no setup.py/setup.cfg/MANIFEST.in or separate in-project packaging backend appears in the complete untruncated trees. No upstream module was imported and no native build, configure, install or dependency installation was performed.

Eight new source blobs are retained with exact base64 transport bytes, verified Git blob SHA-1, source SHA-256 and revision URLs in `private-evidence/review98_6/upstream-manifest.json`. Root tree objects reconstruct to base `f481d84adad1c9499f977677b44ec382a1474728` and target `07852d0eac5bb24658a0efd57d6d54650c4cb557`, agreeing with the pinned commits. CI workflow tree paths are separately verified. Existing selected documentation, loader and CLI source evidence remains sealed in Step 98.3/98.5.

## Nine-question reference-equivalence decisions

These are review recommendations, not activation approvals. Complete original questions, original references, exact proposed requirements and source passages are preserved in [final-reference-review-v1.json](review/step98_6/final-reference-review-v1.json). Six prepared predicates are kept unchanged. The three installation predicates are exactly the pending predicates prepared before this phase; no predicate or threshold was selected after observing a better ranking.

| Question | Original intent preserved | Equivalent question-level evidence | Additional observed chunk difficulty | Necessary evidence removed | Successful-hit meaning |
|---|---|---|---|---|---|
| DOC-Q01 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |
| DOC-Q02 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |
| DOC-Q07 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |
| DOC-Q27 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |
| DOC-Q35 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |
| C-21 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |
| DOC-Q08 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |
| DOC-Q28 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |
| C-23 | YES | YES, with documented scope/limits | NO | NO | Same question-level answer coverage; version-specific representation |

“Equivalent” describes the benchmark question’s evidence objective, not identical wording, identical implementation or guaranteed real execution. The computed distinct unit sets are recorded per question/mode in `final-evaluation.json`. All compared literal predicates co-locate as expected; these observations do not guarantee equivalent granularity under a future chunking/source change. Such changes must pass applicability review.

### DOC-Q01

Generate/validate CLI usage. Original Generate and Validate sections become the two exact command-table rows. Each requirement still needs one answer-bearing chunk; repeated literals in each row resolve to that same chunk. The question does not require every original summary bullet, so no necessary answer evidence is removed. New provider/features elsewhere are not required.

PASS — question-level equivalent; no additional observed retrieval difficulty. Target combined remains an inherited miss; docs improve.

### DOC-Q02

Python validated-JSON to native C++ architecture. Original High-level architecture prose (base docs/index.md:52–62) describes schema, CLI and simulation/native bridge. Target Repository Architecture (25–42) still names the schema, native bindings, runtime admission and JSON-to-SPHinXsys bridge. The representation changes from prose to a directory diagram, not to an additional independent scientific requirement.

PASS — supportable architecture-evidence successor; exact conjunction control below establishes equal observed granularity. This is a comparable reference-unit retrieval loss, not an added-conjunction artifact.

### DOC-Q07

VTP-absent fallback. Original Bounds fallback requires getShapeBounds() plus bounding boxes; target Two-Tier Geometry Strategy:52–55 says getShapeBounds() and axis-aligned constituent bounds. Both literal sets co-locate in one chunk. Target preview source corroborates getter/cache and native-worker paths.

PASS — same documented mechanism/answer intent. Full C++/Qt rendering is NOT EXECUTED; implementation evolution is not a claim of runtime equivalence.

### DOC-Q27

Missing cl remedy. Notes becomes Troubleshooting:96–99; Visual Studio developer shell becomes the specific x64 VS 2022 Developer Shell plus rerun configure. All discriminating terms occupy one chunk.

PASS — same remedy; no necessary evidence removed, added wording does not add a retrieved chunk. A real Windows setup is NOT EXECUTED.

### DOC-Q35

Mock versus live Ollama local/CI tests. Three old table rows become three exact rows in LLM Test Matrix:49–59; provider unit tests are grouped but the same Ollama files/example and CI distinction remain. Each version has one distinct evidence chunk despite three literal units.

PASS — same provider-mode evidence. Expanded provider names are representation discriminators, not new question requirements. Existing example native-core skip remains a qualification; mock does not mean always runnable.

### C-21

Validate documentation plus implementing handler. Keep the _load_config predicate on cmd_validate; only documentation moves to its exact table row. Two required sources stay two required sources. Step 98.5 established identical handler AST at base:332–379 and target:374–421, and error propagation.

PASS — same validation/handler relation; no new source requirement or missing necessary evidence. Combined miss is inherited.

### DOC-Q08

Native extensions into active Linux Python environment. Replace the removed standalone cmake --install literal with the previously prepared native-enabled Option A pip command and its toolchain context. Root/Parent retain the original installation command.

PASS — repository-grounded functional successor under default native-enabled build; statically supported, not a claim that a target install ran successfully.

### DOC-Q28

Same extension installation question for macOS. Target macOS Option A is a native-enabled scikit-build invocation, unlike Option B SPHINXSIM_BUILD_NATIVE=OFF, which installs only the Python layer after a separate build.

PASS — same installation objective and one command-bearing evidence chunk; target macOS execution remains NOT EXECUTED.

### C-23

Linux native installation plus dimension-specific module search. Use the same reviewed Linux Option A command, preserving the original loader/importlib requirement. Loader source is byte-identical across endpoints and tries 2d/3d module names and package-native paths.

PASS — two-source intent preserved; no relaxation of the loader half or replacement by generic build advice.

## DOC-Q02: explicit granularity control

Base reference: one High-level architecture chunk, `doc-ed1f71fdef6ee2092a59ebdf11b9dca5a966aef67c2e37ac7d98e423ca49e3cc`. Target proposal: two literal units, but both are exactly the same singleton `doc-94b7523201c50f66e41510b8c0ab275d2b8a7bc8b53032856ed87e0c77511263` (Repository Architecture:25–42). Therefore the conjunction requires one distinct retrieved chunk, just as a target section-only predicate does. The offline control removes contains_all and proves identical evidence IDs and @5/@10 outcomes for both modes. It is not a scoring alternative chosen to improve a result.

Base architecture evidence ranks 5 combined and 3 documentation-only; target is outside combined top 10 and ranks 8 documentation-only. The target introductory chunk ranks 5 combined and 1 documentation-only and is related to the question; its presence limits any claim of general answer failure. It does not erase the observed loss of the reviewed architecture evidence. Replacing the required architecture evidence by the already highly ranked introduction merely to eliminate the loss is not justified by this comparison and is not proposed.

Conclusion: PASS — the successor is supportable at the original architecture-answer level. FAIL — comparable architecture-unit retrieval at combined @5/@10 and docs @5. The observed loss is not caused by the number of literal clauses or a newly split requirement. Source wording/representation and the competing Corpus changed while frozen BM25 stayed fixed; this is a measured retrieval outcome regression, not evidence of a changed/defective retrieval implementation.

## Installation evidence and limits

| Layer | Base evidence | Target evidence | Judgment |
|---|---|---|---|
| Repository procedure | Linux/macOS Configure and Build includes cmake --install with active-Python prefix | Linux docs:51–67 and macOS docs:42–56 provide single-step python3 -m pip install -v -e plus explicit vcpkg toolchain | Same user objective, changed supported procedure |
| Packaging | pyproject.toml:1–3 selects scikit_build_core.build; :37 packages sphinxsim | Same backend :1–3, package declaration :50; simulation tests disabled via backend definitions :52–53, not native modules | Python packaging invokes a CMake-native backend |
| CMake install targets | CMakeLists.txt:39,121,155 installs both dimension modules into package-native path | :5 defaults native ON; :12–17 OFF returns before native targets; :45 install destination; :158–182 defines/installs dimension modules; :194–200 calls 2d/3d targets | Static native-enabled install chain established |
| Manual preset path | Native output/copy directories are explicitly configured | CMakePresets.json:70–111 enables post-build copies for release presets | OFF Python-layer install must not be used as evidence of native extension installation |
| Loader | Dimension-specific imports and native/build directory searches | Loader bytes unchanged; loader.py:26–43,66–91 | Installed package-native location is searched |
| Existing CI definition | wheel-smoke builds, installs and imports outside source working directory | Target .github/workflows/ci.yml:469–613 retains Ubuntu, Windows, macOS wheel build/install/import checks; :584/:597/:611 | Source-level installation tests exist; target execution not established |

The inferred packaging chain is: native-enabled pip invokes the declared backend, CMake creates and installs `_sphinxsys_core_2d`/`_3d` into `sphinxsim/bindings/native`, and the loader searches that location. This is conditional on successful compilation and installation with the prerequisites and native mode enabled. Official [scikit-build-core configuration documentation](https://scikit-build-core.readthedocs.io/en/stable/configuration/) describes CMake install output entering wheel/site-packages and support for editable installs. It is supporting backend documentation, not a pin for an actual build in this experiment; upstream only requires `scikit-build-core>=0.10`.

Primary pinned sources: [base pyproject](https://github.com/Xiangyu-Hu/SPHinXsim/blob/c4a98ca45496c5d617379f7c08d5053d49d6e20b/pyproject.toml#L1), [target pyproject](https://github.com/Xiangyu-Hu/SPHinXsim/blob/13475c6834d4cac1e90267f7d5e5ad066c5af2f7/pyproject.toml#L1), [base native install targets](https://github.com/Xiangyu-Hu/SPHinXsim/blob/c4a98ca45496c5d617379f7c08d5053d49d6e20b/CMakeLists.txt#L121), [target native install implementation](https://github.com/Xiangyu-Hu/SPHinXsim/blob/13475c6834d4cac1e90267f7d5e5ad066c5af2f7/CMakeLists.txt#L158), [target wheel-smoke definition](https://github.com/Xiangyu-Hu/SPHinXsim/blob/13475c6834d4cac1e90267f7d5e5ad066c5af2f7/.github/workflows/ci.yml#L469).

PASS — existing upstream CI reporting at the exact base commit was observed read-only: [run 44034884425](https://github.com/Xiangyu-Hu/SPHinXsim/actions/runs/44034884425), seven jobs successful, including wheel build/install/import smoke steps on Ubuntu 22.04, macOS 15 and Windows 2022. These are upstream-reported historical outcomes, not a new independent execution or inspection of installed binaries. They corroborate the pre-existing backend/install path.

NOT EXECUTED / NOT ESTABLISHED — target native installation runtime success. The bounded exact-head run listing (total_count 1) returned only successful Deploy Docs run 46506467769; no CI run was returned for that head. This does not establish that no equivalent branch/PR test ever ran. Target source and test definitions support the reference; base CI success is not transferred to target. A full rebuild is not necessary to justify this repository-grounded instruction reference. If successful target installation is required as a separate execution claim, obtain matching existing native CI evidence or separately approve a bounded execution; it remains outside this phase.

## Minimal version-aware applicability design

PASS — proposal prepared; BLOCKED — implementation/activation pending explicit approval. [applicability-interface-design-v1.json](review/step98_6/applicability-interface-design-v1.json) replaces Step 98.5’s tentative complete-document-per-source-pair design with a pinned original reference set plus small per-question reviewed successor overlays. The two exact endpoint documents used in this experiment demonstrate the judgments; they are not a requirement to duplicate 88 references for every upstream commit.

1. Preserve original immutable reference revisions and historical evaluation manifests. Each successor names one question, the superseded reference hash, exact requirements, independently reviewed answer/evidence-unit correspondence, declared source/behavior dependency guards and explicit approval identity.
2. Reuse an approved reference across unrelated upstream commits when its verified dependency guard bytes are unchanged, its exact predicate remains valid and actual Corpus coverage is complete. A conservative first implementation may guard whole declared files. A source change outside those reviewed dependencies needs no new complete reference document.
3. Reuse existing source identities/Git proofs and Q1 unique exact passage, source correspondence and coverage facts. Q1 movement is evidence correspondence, not scientific approval. Modified/removed/ambiguous/unsupported or uncovered evidence, or changed required behavior dependencies, yields REVIEW_REQUIRED/invalid applicability and retains the question in its official denominator. Matching old words alone in a changed dependency is insufficient.
4. Select only explicitly approved successors whose exact guards apply; no fuzzy similarity, LLM judgment, nearest revision, retrieval rank or score-based selection. If no approved valid revision applies, retain unknown/review-required status under current uncertainty budgets.
5. Materialize separate effective reference views for Root, Parent and Candidate before existing evidence.outcomes; record the effective reference revision/hash and applicability proof for each question. Run existing validate/decision routines with unchanged question domains and critical safeguards. Preserve original frozen Q1 reports and historical scores. Critical unit correspondence must be explicitly preserved, never waived by a successful-looking aggregate.

Existing Q1 V1 is intentionally diagnostic (`src/version_aware_evidence.py:255–341`, `docs/version_aware_evidence_v1.md`). It supplies exact source/coverage facts and review-required flags; it neither approves modified meanings nor currently selects admission-reference successors. Current V1 evaluation supplies one reference document to all three observations, so a small separately approved adapter is genuinely required for automatic version-aware activation. No such adapter or general semantic framework is implemented in this phase. Documentary guards do not prove all transitive binary behavior or external dependency compatibility.

## Full-population offline evaluation

PASS — retained original rows and Corpora reproduce the original official result and Step 98.5 partial result exactly. The final inactive document uses all nine reviewed successors for Candidate only; Root and Parent retain their original valid references. All 88 questions / 128 mode rows, official 84 combined / 40 documentation primary populations, original Root bytes, BM25 R2, ranks/scores, thresholds, critical rules and unchanged questions are preserved. No new retrieval query, chunking or simulator construction was run.

| Evaluation | Combined @5 / @10 | Documentation @5 / @10 | Unknown combined / docs | Losses combined @5 / @10; docs @5 / @10 | Decision |
|---|---|---|---|---|---|
| Original official | 53/84 / 56/84 | 33/40 / 33/40 | 9 / 7 | 6 / 8; 6 / 6 | REJECT |
| Step 98.5 six-reference partial | 56/84 / 59/84 | 37/40 / 38/40 | 3 / 2 | 4 / 5; 3 / 2 | REJECT |
| Step 98.6 final nine-reference draft | 59/84 / 62/84 | 39/40 / 40/40 | 0 / 0 | 1 / 2; 1 / 0 | REJECT |

Root and Parent original counts remain 59/84 @5,64/84 @10 and 39/40 at both documentation cutoffs. New-loss and Root cumulative-loss sets coincide in this retained case. Final percentages are combined 70.2381% / 73.8095%, documentation 97.5% / 100%. Floors (combined 60/65%, documentation 90/90%) pass. Unknowns are zero in both official primary populations, so the unchanged budget of one passes. Critical failures remain zero.

Final draft remaining reasons are exactly `RETRIEVAL_REGRESSION_BUDGET_EXCEEDED` and `CUMULATIVE_REGRESSION_BUDGET_EXCEEDED`: combined @10 has two gross losses against Parent and against Root, exceeding each unchanged budget of one. Combined @5 and docs @5 each have only DOC-Q02 loss and pass the one-loss bound; docs @10 has none. Net combined @5 equality does not cancel the gross DOC-Q02 loss.

Confirmed comparable retrieval regressions: DOC-Q02 combined @5/@10 and docs @5; B-14 combined @10 (rank 9→16, unchanged definition). There are no remaining unknown or non-equivalent comparisons among the nine reviewed documentary judgments at these exact endpoints. Runtime install/render success and general future guard completeness remain explicitly unverified; they are not converted into benchmark unknowns for a source-grounded procedural question.

Inherited resolved combined misses remain 24 @5 and 20 @10; docs has zero inherited misses at either cutoff after requalification. Complete IDs are recorded in final-evaluation.json. DOC-Q01 and C-21 combined misses remain inherited. Critical C-28/C-29/C-30 incomplete retrieval remains visible as verified inherited debt; these may also appear in primary inherited-miss lists, so categories must not be added as disjoint populations. No inherited miss or critical evidence safeguard is omitted.

## Scientific decision and recommended scope

PASS — the nine references are supportable as inactive, version-aware question-level judgments, with installation claims limited to documented/static behavior and explicitly labeled upstream historical CI. Approve/reject them explicitly before activation. FAIL — the Candidate still fails the fixed scientific admission policy in the final draft. The original official Hosted rejection remains exactly unchanged; the Candidate is unadmitted and unactivated.

The residual rejection is attributable to two real benchmark evidence-unit ranking losses under the current gross-loss policy, not unresolved installation semantics or a demonstrated conjunction granularity penalty. The one-loss budgets are explicitly engineering acceptance limits (`threshold_basis: ENGINEERING_ACCEPTANCE_NOT_VALIDATED_PERFORMANCE`), not statistically established universal performance cutoffs. Their optimality is not established by this one Candidate; this is not a justification for relaxing them to two.

Smallest justified resolution: retain this Candidate’s rejection, finish explicit reference/adapter review, and freeze the completed engineering behavior with these scientific limits documented. No additional publication/recovery/transaction/authorization/deployment runtime changes are needed. Do not optimize retrieval for B-14 or DOC-Q02. If an admitted new Candidate is later required, evaluate another genuine update under approved references and unchanged policy, or undertake a separately motivated benchmark-wide policy/retrieval study; there is no justified automatic admission fix in this phase.

BLOCKED — future automatic use of the reviewed successors needs the small applicability boundary approved and implemented in a later authorized phase, then focused verification and refreshed affected source contracts. That prospective maintenance change is distinct from this finished review; no runtime modifications were made now.

## Artifacts and stop state

- Final inactive effective Candidate references: [candidate-references-offline-v2.json](review/step98_6/candidate-references-offline-v2.json), SHA-256 `8d2bf326692401a8386e1f3e6710123bbaff4a1b564255042d9403c567b35f7f`.
- Nine-question review: SHA-256 `6a3bdf5999869cb2a82dce842c7eb73d5ad2e9436203e61c244cc617fff6b283`.
- Applicability design: SHA-256 `e649eef11a95bc57526072281b91e1928b979d4216abddac0fc55f551c2fcead`.
- Full original/partial/final decisions, per-question evidence-unit controls and unchanged-population observations: `private-evidence/review98_6/final-evaluation.json`.
- Readiness and approvals: [STEP98_6_CODE_FREEZE_READINESS.md](STEP98_6_CODE_FREEZE_READINESS.md).

No push, merge, workflow dispatch, Release publication, Variables/Secrets/App permission change, real Parent advancement, Registry/Genesis mutation, reference activation, Code Freeze declaration or deployment occurred. STOP after local review/preparation.
