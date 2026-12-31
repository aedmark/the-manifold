# Vedas Roadmap

Stable IDs: `P<phase>-<nn>`. Never renumbered or repurposed.
Status boxes: `[ ]` planned, `[~]` in progress, `[x]` finished, `[-]` dropped.

## Phase 1: Vedic Memory Architecture

- [x] P1-01: Fork The Manifold into dedicated `vedas/` experimental directory with core documents
- [x] P1-02: Codify Śruti Invariants specification in `docs/INVARIANTS.md` (`INV-NNN` schema)
- [x] P1-03: Formalize Pramāṇa provenance tags (`[OBSERVED]`, `[DEDUCED]`, `[CONTRACT]`, `[HYPOTHESIS]`, `[UNTESTED]`)
- [x] P1-04: Implement Sūtra-dense formulation for decisions in `docs/DECISIONS.md`
- [x] P1-05: Author `tools/check_vedas.py` with Ghana-pāṭha reciprocal verification

## Phase 2: Tooling and Reciprocal Verification

- [x] P2-01: Add automated Sūtra word-density linter to `check_vedas.py`. Warns, never fails, and gets louder with extra words times sessions survived (`D-007`, 2026-12-31)
- [x] P2-02: Implement AST-level cross-validation between `docs/INVARIANTS.md` and codebase code contracts. Python only: cited IDs, marked constants, files named under **Enforcement**, and the standard-library rule (`D-010`, 2026-12-31)
- [x] P2-03: Add automated Pramāṇa tag consistency validator checking test run logs against handoff claims. Runs are recorded with `--record`; a contradicted claim fails, and a missing or old run warns (`D-011`, 2026-12-31)
- [x] P2-04: Add token entropy to `check_vedas.py`, split from P2-01 (`D-008`). Floor 0.72, set from Vedas rules and five hand-padded ones. On text not used to set it: flagged 10 of 12 short and 9 of 14 long padded rules written by `gemma4:12b`, and 1 of 34 tight rules from Mellon and Totally (one run each, 2026-12-31)
- [x] P2-05: Check citations and marked constants (`D-010`) in more languages than Python: JavaScript, TypeScript, Go, Rust, Java, C, C++, C#, Ruby, and shell. One pattern per language finds comments; no parser is added (`D-012`, 2026-12-31)
- [ ] P2-06: Extend the import check (`D-010`) to languages whose standard library can be recognized from the import itself: Node (its built-in modules), Go, and Rust. Builds on P2-05. Done when a planted outside import fails in each, and a local module passes; other languages stay unchecked and `docs/TESTING.md` says so

## Phase 3: Agentic Rigour Experiments

- [ ] P3-01: Benchmark context retention of standard Manifold vs Vedas Sūtra compression across 20 simulated sessions
- [ ] P3-02: Measure hallucination rate on unverified assertions with and without mandatory Pramāṇa tagging
- [ ] P3-03: Document comparative findings in `docs/DECISIONS.md`

## Phase 4: Hermeneutic Circle & Epistemic Inquiry

- [x] P4-01: Codify Anti-Superimposition (*Adhyāsa-Nirāsa*, `INV-010`) during *Śravaṇa* to separate observed repository contracts from pre-trained model priors
- [x] P4-02: Formalize the Spiral Kalpa Loopback (*Āvartana*, `INV-009`) returning from *Nididhyāsana* or *Pramāṇa-Parīkṣā* to *Manana* when part-whole assumptions break
- [x] P4-03: Codify Textual Resistance (*Anstoß* / *Pratibandha*, `INV-007`, `INV-009`) as a mandatory stop-and-inquire trigger prohibiting silent workarounds
- [x] P4-04: Enforce Origin-Question Reconstruction (*Pūrva-Pakṣa* / Chesterton's Fence, `INV-004`, `INV-009`) before altering or removing existing constraints

**What Phase 4 taught:** Post-hoc verification catches false claims after execution, whereas pre-execution inquiry (*Praśna*), prior-purging (*Adhyāsa-Nirāsa*), and spiral loopback (*Āvartana*) prevent silent assumptions before code is written.

## Phase 5: Local Assistance (Sahāyaka)

- [x] P5-01: Add optional local-model delegation (`tools/local_model.py`, `AGENTS.md` rules, `D-005`), requested by the maintainer (2026-12-23)
- [x] P5-02: Compare `qwen4` with `gemma4:12b` on the same seven tasks, and confirm that a real model unloads after a minute idle. `gemma4:12b`: 6 of 7, 1 to 14 s each. `qwen4`: 6 of 7, 1 to 135 s, one timeout at 170 s. `gemma4:12b` unloaded after 61 s (one run each, 16 GB GPU, 30 GB RAM, 2026-12-23)

**What P5-01 taught:** A helper saves context only when it reads the source itself; its word stays `[HYPOTHESIS]` until checked.
