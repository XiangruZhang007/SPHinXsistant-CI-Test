# Step 98.5 — Reference Requalification Proposal

**Status: PASS — local preparation and offline reproduction. BLOCKED — reference approval, activation and Candidate admission.**

This proposal is an inactive, separately versioned review artifact. Original questions, V1 references, policy thresholds, benchmark populations and Hosted reports remain byte-identical. No reference was selected because it ranked highly. Exact source passages establish the proposed answer predicates before the unchanged saved rankings are evaluated.

## Subject and evidence

- Hosted run: `46793348942`; Artifact: `15563521791`.
- Candidate: `sha256-3ae208522d2df62af7ac25cf63cf31b61f8a4d15f6e95d79bc95e87bffbd1799`.
- Artifact ZIP SHA-256: `e1e30d75dd549175af08275b6071437c02edd8ef0548062dd173266d68658357`.
- Candidate Corpus: `0d43b09e68e833021e7561ed60735469f0df6f8771342aa97b53ecc2f09f7b66`; Root and Parent Corpus: `280c1577e2821584e72219324513a7e290b53b0022f913f71545a3d40d45fe83`.
- Root/Parent upstream pair: `{"SPHinXsim": "c4a98ca45496c5d617379f7c08d5053d49d6e20b", "SPHinXsys": "64d6069f7469c4171f7807e7e3118a6d7dee06a5"}`.
- Candidate upstream pair: `{"SPHinXsim": "13475c6834d4cac1e90267f7d5e5ad066c5af2f7", "SPHinXsys": "c13c78b6304acbf22f9263c72ebf0037969b6c94"}`.
- Original references SHA-256: `df325c7f6cabc55b199ddfb1862c55749271a1c3f02a42252f4d533136c41186`.
- Benchmark SHA-256: `bac0b31b74410eaff00246e628187ee07c4aaefb8747ad076f090393b71d1ab7`.

All 3,666 sealed run members were rehashed. Selected source blobs and Git tree proofs for both revisions were checked again. Original V3 observations and the complete original decision were reproduced exactly. Existing Step 98.3 evidence was read without modification.

Machine-readable draft: [reference-proposal-v1.json](review/step98_5/reference-proposal-v1.json), SHA-256 `87fd3924aae13a45a29f18fb741a63bf61582023354116f49a594865601897b5`. It preserves each original question and complete original reference alongside the exact proposed requirements, revisions, source hashes and supporting line passages. The complete Candidate-only V1 document for this offline experiment is [candidate-references-offline-v1.json](review/step98_5/candidate-references-offline-v1.json), SHA-256 `17cd2a92393abf4d10df3c3e17537f74d610c91ed4dc7df3859894f041e63dbb`. Neither file is a configured runtime reference.

## Per-question review

### DOC-Q01

Original question: How do I generate a simulation config from a description and validate config.json using the SPHinXsim CLI?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "DOC-Q01",
  "rationale": "Question-specific evidence; inherited failure remains diagnostic and counts against quality floors.",
  "requirements": [
    {
      "contains_all": [],
      "path": "repos/SPHinXsim/docs/cli-usage.md",
      "section_title": "Generate",
      "symbol": null
    },
    {
      "contains_all": [],
      "path": "repos/SPHinXsim/docs/cli-usage.md",
      "section_title": "Validate",
      "symbol": null
    }
  ]
}
```

**STRUCTURAL; PREPARED_FOR_EXPLICIT_REVIEW.** Generate and Validate sections became precise command-table rows; original author/validate intent remains applicable. CLI generate/validate test assertions are retained; cmd_validate AST is identical.

Applicability: YES.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "`sphinxsim generate \"DESC\" [-o FILE]`",
      "Generate a new validated `SimulationConfig`"
    ],
    "path": "repos/SPHinXsim/docs/cli-usage.md",
    "section_title": "AI Authoring & Agentic Turns",
    "symbol": null
  },
  {
    "contains_all": [
      "`sphinxsim validate [FILE]`",
      "`config.json` (default)"
    ],
    "path": "repos/SPHinXsim/docs/cli-usage.md",
    "section_title": "Templates, Backup & Validation",
    "symbol": null
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/cli-usage.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `71ba17a469d0e03e0622030396f0d691e7cf5a53dc2c804a832c872c80ee8aee`; Git blob `e2d96e98163fa966c471f00b8043e31daa8132a2`; supporting lines 178, 193.
- target `repos/SPHinXsim/docs/cli-usage.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `afda6d8608b211f7228b81a4f863a49a6aa8c6b35ccfc5e3b8664a119e2a702f`; Git blob `365629b846aa8fd0d323c867a86f6f0c9d8ee55b`; supporting lines 69, 75, 79, 84.

Uncertainty: Reference approval pending; no full upstream or host execution claimed.

Offline substitution: EXECUTED, conditional draft judgment only.

### DOC-Q02

Original question: How does the SPHinXsim Python workflow connect validated JSON configurations to the SPHinXsys C++ backend?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "DOC-Q02",
  "rationale": "Question-specific evidence; inherited failure remains diagnostic and counts against quality floors.",
  "requirements": [
    {
      "contains_all": [],
      "path": "repos/SPHinXsim/docs/index.md",
      "section_title": "High-level architecture",
      "symbol": null
    }
  ]
}
```

**STRUCTURAL; PREPARED_FOR_EXPLICIT_REVIEW.** Architecture diagram renamed and expanded. Python schemas and native C++ bridge remain named explicitly; intro independently states validated JSON plus native bindings. No execution proof claimed.

Applicability: YES.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "# Pydantic SimulationConfig schemas",
      "# C++ simulation builders bridging JSON to SPHinXsys"
    ],
    "path": "repos/SPHinXsim/docs/index.md",
    "section_title": "Repository Architecture",
    "symbol": null
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/index.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `b78c86a8d0cb024ee742712fbd11511a89a68df0c10520346b5b1c2d599e90dc`; Git blob `487df8746392bb570dc51f41e1c808d7c1bcaab0`; supporting lines 52.
- target `repos/SPHinXsim/docs/index.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `a690b7fb87ffe64484854ef5a7905c6049a9d5e5fbeb10656d8d1adb0b996b3e`; Git blob `a621bcafcdf9742123f7457f1844630054551e35`; supporting lines 25, 29, 37.

Uncertainty: Reference approval pending; no full upstream or host execution claimed.

Offline substitution: EXECUTED, conditional draft judgment only.

### DOC-Q07

Original question: What does SPHinXsim visualization do when VTP geometry files are not produced?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "DOC-Q07",
  "rationale": "Question-specific evidence; inherited failure remains diagnostic and counts against quality floors.",
  "requirements": [
    {
      "contains_all": [
        "getShapeBounds()",
        "bounding boxes"
      ],
      "path": "repos/SPHinXsim/docs/visualization.md",
      "section_title": "Bounds fallback",
      "symbol": null
    }
  ]
}
```

**REPRESENTATIONAL_AND_IMPLEMENTATION_EVOLUTION; PREPARED_FOR_EXPLICIT_REVIEW.** Bounds fallback moved from heading to numbered item, bounding boxes renamed axis-aligned bounds. Target preview source explicitly calls builder.getShapeBounds and caches filtered bounds. Isolated native path is new; full native/render behavior not executed.

Applicability: YES.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "getShapeBounds()",
      "axis-aligned bounds for constituent sub-shapes"
    ],
    "path": "repos/SPHinXsim/docs/visualization.md",
    "section_title": "Two-Tier Geometry Strategy",
    "symbol": null
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/visualization.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `2fc9f47b375f4b87cb780806d83ea2d95a7df0a85dea4364b07c10b90d6545e1`; Git blob `ee8233435511dca197346427b860cc620cd054f5`; supporting lines 287, 289, 290.
- target `repos/SPHinXsim/docs/visualization.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `14e6c982525839820abd7e93da6adacd5eb0b33a7d81978713ca41715bd99bb6`; Git blob `f76d5e537aaa1ba4f6feea1e8bdecf6d357c86ff`; supporting lines 52, 55.

Uncertainty: Bounds fallback moved from heading to numbered item, bounding boxes renamed axis-aligned bounds. Target preview source explicitly calls builder.getShapeBounds and caches filtered bounds. Isolated native path is new; full native/render behavior not executed.

Offline substitution: EXECUTED, conditional draft judgment only.

### DOC-Q08

Original question: How do I install the compiled C++ extension modules into the active Python environment on Linux?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "DOC-Q08",
  "rationale": "Require the installation command asked for, rather than adjacent memory/parallel-build advice co-located in the retained chunk.",
  "requirements": [
    {
      "contains_all": [
        "cmake --install build-integrated --prefix"
      ],
      "path": "repos/SPHinXsim/docs/installation-linux.md",
      "section_title": null,
      "symbol": null
    }
  ]
}
```

**SEMANTIC; BLOCKED_NATIVE_INSTALL_PROOF.** Standalone cmake --install command was removed. Native pip build is documented; Python-only SPHINXSIM_BUILD_NATIVE=OFF cannot prove extension installation. Build configuration is absent from sealed selected sources; native install proof pending.

Applicability: YES; installation answer requires semantic review.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "CMAKE_TOOLCHAIN_FILE",
      "python3 -m pip install -v -e \".[dev,cad,chatbot,mcp,results,rl,visualization]\""
    ],
    "path": "repos/SPHinXsim/docs/installation-linux.md",
    "section_title": "Option A: Single-Step `pip install` (Recommended)",
    "symbol": null
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/installation-linux.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `14cb842456b0221e54e42d04a16dea1e1000fec07ed54bbbda37fca9921261f9`; Git blob `5cb7a2f949ce568425900327f098439ff3e394f2`; supporting lines 79.
- target `repos/SPHinXsim/docs/installation-linux.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `52a9f5d23cd9b0ad0045625bee7a55d3e21162ebe932406155654d731fd89cf7`; Git blob `d441fb5b6c8f69ab3c85d8be1196a8159dd25e9c`; supporting lines 51, 56, 57, 64, 65, 73.

Uncertainty: Standalone cmake --install command was removed. Native pip build is documented; Python-only SPHINXSIM_BUILD_NATIVE=OFF cannot prove extension installation. Build configuration is absent from sealed selected sources; native install proof pending.

Offline substitution: NOT EXECUTED; original unresolved predicate deliberately retained.

### DOC-Q27

Original question: What should I do if cl is not found when building SPHinXsim on Windows?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "DOC-Q27",
  "rationale": "Question-specific evidence; inherited failure remains diagnostic and counts against quality floors.",
  "requirements": [
    {
      "contains_all": [
        "`cl` is not found",
        "Visual Studio developer shell"
      ],
      "path": "repos/SPHinXsim/docs/installation-windows.md",
      "section_title": "Notes",
      "symbol": null
    }
  ]
}
```

**REPRESENTATIONAL; PREPARED_FOR_EXPLICIT_REVIEW.** Notes renamed Troubleshooting; Visual Studio developer shell specialized to x64 VS 2022 Developer Shell. Same missing-cl remedy, not a claim that a real Windows build passed.

Applicability: YES.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "`cl` is not found",
      "x64 VS 2022 Developer Shell",
      "rerun configure"
    ],
    "path": "repos/SPHinXsim/docs/installation-windows.md",
    "section_title": "Troubleshooting",
    "symbol": null
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/installation-windows.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `0ee86a574452af1f26cc8c4117e55d1b1206a1c85dba44c49bf4ad94ffd936df`; Git blob `009b4676c28aa6e0412f779858611153e49d6172`; supporting lines 118, 120.
- target `repos/SPHinXsim/docs/installation-windows.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `78129a964d207b1855ffcec4562710c157ba72c19434d3b2671780d68817406e`; Git blob `f0bebb72dc702c000e723b20d173480dfc071c0f`; supporting lines 96, 98.

Uncertainty: Reference approval pending; no full upstream or host execution claimed.

Offline substitution: EXECUTED, conditional draft judgment only.

### DOC-Q28

Original question: How do I install compiled SPHinXsim extensions into the active Python environment on macOS?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "DOC-Q28",
  "rationale": "Require the installation command asked for, rather than adjacent memory/parallel-build advice co-located in the retained chunk.",
  "requirements": [
    {
      "contains_all": [
        "cmake --install build-integrated --prefix"
      ],
      "path": "repos/SPHinXsim/docs/installation-macos.md",
      "section_title": null,
      "symbol": null
    }
  ]
}
```

**SEMANTIC; BLOCKED_NATIVE_INSTALL_PROOF.** Same native installation uncertainty as Linux; actual macOS build/install behavior is not established by adjacent Python-layer installation commands.

Applicability: YES; installation answer requires semantic review.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "CMAKE_TOOLCHAIN_FILE",
      "python3 -m pip install -v -e \".[dev,cad,chatbot,mcp,results,rl,visualization]\""
    ],
    "path": "repos/SPHinXsim/docs/installation-macos.md",
    "section_title": "Option A: Single-Step `pip install` (Recommended)",
    "symbol": null
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/installation-macos.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `d59de58db7ed45f49d4e00adca81d9de72c07fe384052df35005602d1f044fd7`; Git blob `9bae8da53a6796529c750553c2604b3a239cae96`; supporting lines 77.
- target `repos/SPHinXsim/docs/installation-macos.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `e984a1e4ba82c6a0b7755dfb2fc6065c51625698629e8a17a8fc5e98e99cf240`; Git blob `3387cc59089b6fc46fa545b0d1992c8fb7e113a0`; supporting lines 42, 45, 46, 53, 54, 61.

Uncertainty: Same native installation uncertainty as Linux; actual macOS build/install behavior is not established by adjacent Python-layer installation commands.

Offline substitution: NOT EXECUTED; original unresolved predicate deliberately retained.

### DOC-Q35

Original question: Which SPHinXsim LLM tests use mocks and which require live Ollama locally or in CI?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "DOC-Q35",
  "rationale": "Question-specific evidence; inherited failure remains diagnostic and counts against quality floors.",
  "requirements": [
    {
      "contains_all": [
        "| `tests/test_ollama_llm.py` | Mocked only | Mocked only |",
        "| `tests/test_ollama_llm_integration.py` | Live Ollama when available, otherwise skipped | Skipped |",
        "| `examples/test_nlp_to_simulation.py` | Mocked case plus live Ollama case when available | Mocked case only, live Ollama skipped |"
      ],
      "path": "repos/SPHinXsim/docs/llm-testing.md",
      "section_title": null,
      "symbol": null
    }
  ]
}
```

**STRUCTURAL; PREPARED_FOR_EXPLICIT_REVIEW.** Exact old rows regrouped into provider test matrix. Mock HTTP unit tests and CI/unreachable live skip guards independently inspected. Native example additionally skips when core unavailable; documented matrix describes provider mode, not unconditional execution.

Applicability: YES.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "| `tests/test_ollama_llm.py`, `tests/test_openai_llm.py`, `tests/test_nvidia_nim_llm.py` | Provider adapter unit tests | Mocked | Mocked |",
      "| `tests/test_ollama_llm_integration.py` | Live Ollama inference | Runs when Ollama is reachable | Skipped |",
      "| `examples/test_nlp_to_simulation.py` | End-to-end NLP-to-simulation example | Mocked + live Ollama when available | Mocked only |"
    ],
    "path": "repos/SPHinXsim/docs/llm-testing.md",
    "section_title": "LLM Test Matrix",
    "symbol": null
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/llm-testing.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `b33231223f898a6bf9b74551c3934f48f4d2a23ea675d2aea1aa9ea0cca981ea`; Git blob `2cfa2c795cff46c4721298c506f913cfe42372b9`; supporting lines 9, 10, 11.
- target `repos/SPHinXsim/docs/llm-testing.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `a9261b9ca5eb16581478d6ca1e880f424b161909d95f59a00b62019c94c58a7a`; Git blob `db3290cfa17b50019775ea4fa7a4e30a392d444e`; supporting lines 49, 57, 58, 59.

Uncertainty: Reference approval pending; no full upstream or host execution claimed.

Offline substitution: EXECUTED, conditional draft judgment only.

### C-21

Original question: What does the CLI guide say about Validate and which source handler performs it?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "C-21",
  "rationale": "Question-specific evidence; inherited failure remains diagnostic and counts against quality floors.",
  "requirements": [
    {
      "contains_all": [],
      "path": "repos/SPHinXsim/docs/cli-usage.md",
      "section_title": "Validate",
      "symbol": null
    },
    {
      "contains_all": [
        "_load_config"
      ],
      "path": "repos/SPHinXsim/sphinxsim/cli.py",
      "section_title": null,
      "symbol": "cmd_validate"
    }
  ]
}
```

**STRUCTURAL; PREPARED_FOR_EXPLICIT_REVIEW.** Validate row moved to Templates, Backup & Validation. cmd_validate remains identical AST and calls _load_config before return; unchanged handler predicate retained.

Applicability: YES.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "`sphinxsim validate [FILE]`",
      "`config.json` (default)"
    ],
    "path": "repos/SPHinXsim/docs/cli-usage.md",
    "section_title": "Templates, Backup & Validation",
    "symbol": null
  },
  {
    "contains_all": [
      "_load_config"
    ],
    "path": "repos/SPHinXsim/sphinxsim/cli.py",
    "section_title": null,
    "symbol": "cmd_validate"
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/cli-usage.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `71ba17a469d0e03e0622030396f0d691e7cf5a53dc2c804a832c872c80ee8aee`; Git blob `e2d96e98163fa966c471f00b8043e31daa8132a2`; supporting lines 193.
- base `repos/SPHinXsim/sphinxsim/cli.py` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `29be7141dcf700d2f4b648829019680b89d6d827e6481f5ea52370f66a0b5528`; Git blob `a6a686c7b4c15f93dbe73f25d412eb3095998589`; supporting lines 83, 244, 334, 385, 509, 616, 791, 891, 926, 980.
- target `repos/SPHinXsim/docs/cli-usage.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `afda6d8608b211f7228b81a4f863a49a6aa8c6b35ccfc5e3b8664a119e2a702f`; Git blob `365629b846aa8fd0d323c867a86f6f0c9d8ee55b`; supporting lines 69, 75.
- target `repos/SPHinXsim/sphinxsim/cli.py` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `c0559b42b7c6bb6d424000451d98ceb8592c993df239a2b04fb5f57649e658d8`; Git blob `d390da881d964cbfb053dd31c1d49fcfacf4e681`; supporting lines 84, 286, 376, 427, 555, 1056, 1237, 1454, 1562, 1659, 1746.

Uncertainty: Reference approval pending; no full upstream or host execution claimed.

Offline substitution: EXECUTED, conditional draft judgment only.

### C-23

Original question: How does the Linux installation guide install extensions and how does the Python loader search dimension-specific modules?

Original reference (preserved verbatim as data):

```json
{
  "critical": false,
  "id": "C-23",
  "rationale": "Question-specific evidence; inherited failure remains diagnostic and counts against quality floors.",
  "requirements": [
    {
      "contains_all": [
        "cmake --install"
      ],
      "path": "repos/SPHinXsim/docs/installation-linux.md",
      "section_title": null,
      "symbol": null
    },
    {
      "contains_all": [
        "importlib.import_module"
      ],
      "path": "repos/SPHinXsim/sphinxsim/bindings/loader.py",
      "section_title": null,
      "symbol": null
    }
  ]
}
```

**SEMANTIC; BLOCKED_NATIVE_INSTALL_PROOF.** Linux installation evidence changed; loader source is byte-identical, retaining importlib.import_module. Correct loader half does not discharge installation half.

Applicability: YES; installation answer requires semantic review.

Candidate-specific proposed requirements:

```json
[
  {
    "contains_all": [
      "CMAKE_TOOLCHAIN_FILE",
      "python3 -m pip install -v -e \".[dev,cad,chatbot,mcp,results,rl,visualization]\""
    ],
    "path": "repos/SPHinXsim/docs/installation-linux.md",
    "section_title": "Option A: Single-Step `pip install` (Recommended)",
    "symbol": null
  },
  {
    "contains_all": [
      "importlib.import_module"
    ],
    "path": "repos/SPHinXsim/sphinxsim/bindings/loader.py",
    "section_title": null,
    "symbol": null
  }
]
```

Source evidence (all paths are relative to the indicated upstream source tree):

- base `repos/SPHinXsim/docs/installation-linux.md` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `14cb842456b0221e54e42d04a16dea1e1000fec07ed54bbbda37fca9921261f9`; Git blob `5cb7a2f949ce568425900327f098439ff3e394f2`; supporting lines 79.
- base `repos/SPHinXsim/sphinxsim/bindings/loader.py` @ `c4a98ca45496c5d617379f7c08d5053d49d6e20b`; source SHA-256 `7a634c126d8929cc1e5ad0db9a484a759e25c63f0ae5c32f037995a899095ee9`; Git blob `6185b4319b999acfce0c8a4fa88118fa18f239e7`; supporting lines 87, 120.
- target `repos/SPHinXsim/docs/installation-linux.md` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `52a9f5d23cd9b0ad0045625bee7a55d3e21162ebe932406155654d731fd89cf7`; Git blob `d441fb5b6c8f69ab3c85d8be1196a8159dd25e9c`; supporting lines 51, 56, 57, 64, 65, 73.
- target `repos/SPHinXsim/sphinxsim/bindings/loader.py` @ `13475c6834d4cac1e90267f7d5e5ad066c5af2f7`; source SHA-256 `7a634c126d8929cc1e5ad0db9a484a759e25c63f0ae5c32f037995a899095ee9`; Git blob `6185b4319b999acfce0c8a4fa88118fa18f239e7`; supporting lines 87, 120.

Uncertainty: Linux installation evidence changed; loader source is byte-identical, retaining importlib.import_module. Correct loader half does not discharge installation half.

Offline substitution: NOT EXECUTED; original unresolved predicate deliberately retained.

## Behavior evidence and limits

PASS — six bounded upstream source checks in `private-evidence/implementation98_5/source-review-tests.log`: identical `cmd_validate` AST at Parent lines 332–379 and Candidate lines 374–421; both extracted handlers call `_load_config(config.json)` and preserve its nonzero return; generate/validate test assertions remain present; loader bytes are identical; both versions of live-test CI detection and the reachable/CI skip truth table were exercised; target bounds getter/cache/native-worker call sites were inspected.

Source review additionally shows mocked `urllib.request.urlopen` in provider unit tests and explicit CI/unreachable guards in `examples/test_nlp_to_simulation.py:242` and `tests/test_ollama_llm_integration.py:41`. The example also requires importable native core before its mock or live case. These checks do not execute the full upstream test suites, native compilation, GUI rendering, Windows shell setup, Linux installation or macOS installation. Those are NOT EXECUTED. DOC-Q07 has source support for the documented fallback; full C++/Qt behavior remains unverified.

BLOCKED — DOC-Q08, DOC-Q28 and C-23 native-install semantics. The selected original Artifact does not contain the build configuration required to prove the new native pip installation path. The Python-only `SPHINXSIM_BUILD_NATIVE=OFF` command is insufficient. Smallest next step: review exact upstream build configuration and native installation tests at the two pinned revisions, then explicitly approve or reject the installation-specific predicates. Do not substitute adjacent build-parallelism or Python-layer text.

## Original versus partial proposal evaluation

The original fixed 88 questions produce 128 mode/question rows; official primary denominators remain 84 combined and 40 documentation-only. Root and Parent use original references valid at their old source pair. Only Candidate uses the six prepared replacements, and only at its exact source pair. The three installation questions retain their original unresolved predicates. Original retrieval rows, top-10 IDs, scores, Corpus bytes and frozen R2 are unchanged.

| Evaluation | Combined @5 / @10 | Docs @5 / @10 | Combined/docs unknown | New and Root losses combined @5/@10; docs @5/@10 | Decision |
|---|---|---|---|---|---|
| Original Hosted V3 reproduced | 53/84 / 56/84 | 33/40 / 33/40 | 9/7 | 6/8; 6/6 | REJECT |
| Inactive six-question proposal | 56/84 / 59/84 | 37/40 / 38/40 | 3/2 | 4/5; 3/2 | REJECT |

Original reasons: `ABSOLUTE_QUALITY_FLOOR_FAILED, CUMULATIVE_REGRESSION_BUDGET_EXCEEDED, MAPPING_UNCERTAINTY_BUDGET_EXCEEDED, RETRIEVAL_REGRESSION_BUDGET_EXCEEDED`. Partial-proposal reasons: `CUMULATIVE_REGRESSION_BUDGET_EXCEEDED, MAPPING_UNCERTAINTY_BUDGET_EXCEEDED, RETRIEVAL_REGRESSION_BUDGET_EXCEEDED`. Proposed combined scores are 66.667% / 70.238%, docs 92.5% / 95%; floors alone pass, while unchanged uncertainty and loss budgets still fail. Root and new-loss sets coincide because original Root and Parent observations coincide.

The proposed DOC-Q02 reference resolves but is still missed in combined @5/@10 and docs @5. DOC-Q01 and C-21 remain combined retrieval misses after resolution. B-14 remains a separate resolved @10 regression (rank 9 → 16), with no retrieval optimization. Critical failures remain zero and inherited C-28/C-29/C-30 incompleteness remains visible. The original official Candidate remains rejected and unadmitted. No sensitivity result is an admission credential.

## Smallest pending interface and approvals

BLOCKED — active V1 references support exact scope and conjunctive literals but cannot dispatch predicates by exact upstream revision. A single global replacement would invalidate older Corpora. Minimum proposal: explicitly pin one complete reference document per approved source pair, reject unrecognized pairs, and define corresponding evidence units before any critical-reference migration. This offline script manually selects the two exact documents and does not implement a runtime dispatch interface or semantic-reference framework. All six prepared changes are noncritical; critical references are unchanged.

Separate explicit decisions are needed for reference judgments, three installation semantics, the version-selection interface, active reference bindings and any later Code Freeze/deployment migration. None is granted here.
