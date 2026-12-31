# Totally Roadmap (The Plan)

Stable Task IDs: `P<phase>-<nn>`. Never renumbered or repurposed.
Status boxes: `[ ]` planned, `[~]` in progress, `[x]` finished, `[-]` dropped.

## Phase 1: Setting Up the Essentials

- [x] P1-01: Establish `totally/` as the plain-English and Valley-Girl sibling of `vedas/` and `mellon/`
- [x] P1-02: Codify the Ten Non-Negotiables in `docs/INVARIANTS.md` (`INV-001` through `INV-010`)
- [x] P1-03: Formalize Receipt Tags (`[SAW_IT_MYSELF]`, `[OBVIOUSLY]`, `[GOSPEL]`, `[VIBE_CHECK]`, `[NO_RECEIPTS]`)
- [x] P1-04: Author `docs/GLOSSARY.md` mapping Valley terms, Middle-earth tropes, Vedic epistemology, and root Manifold
- [x] P1-05: Author `tools/check_totally.py` (The Vibe Linter) and the interactive Field Manual (`index.html`)

**What Phase 1 taught:** Packaging formal epistemic discipline into approachable pop-culture idioms removes intimidation without sacrificing one ounce of mechanical rigor.

## Phase 2: Tooling and Enforcement

- [x] P2-01: Add automated proposition word-density linter (<25 words per rule) to `check_totally.py`. Warns, never fails, and gets louder with extra words times sessions survived (`D-007`, 2026-12-31)
- [x] P2-02: Implement AST-level cross-validation between `docs/INVARIANTS.md` and codebase contracts. Python only: cited IDs, marked constants, files named under **Enforcement**, and the standard-library rule (`D-010`, 2026-12-31)
- [x] P2-03: Add automated Receipt validator comparing test runner outputs against `docs/HANDOFF.md` claims. Runs are recorded with `--record`; a contradicted claim fails, and a missing or old run warns (`D-011`, 2026-12-31)
- [x] P2-04: Add token entropy to `check_totally.py`, brought over from Vedas (`D-008`), requested by the maintainer. Floor 0.72, set from Vedas rules and five hand-padded ones. On text not used to set it: flagged 10 of 12 short and 9 of 14 long padded rules written by `gemma4:12b`, and none of 14 real propositions from Mellon and Totally (one run each, 2026-12-31)
- [x] P2-05: Check citations and marked constants (`D-010`) in more languages than Python: JavaScript, TypeScript, Go, Rust, Java, C, C++, C#, Ruby, and shell. One pattern per language finds comments; no parser is added (`D-012`, 2026-12-31)
- [ ] P2-06: Extend the import check (`D-010`) to languages whose standard library can be recognized from the import itself: Node (its built-in modules), Go, and Rust. Builds on P2-05. Done when a planted outside import fails in each, and a local module passes; other languages stay unchecked and `docs/TESTING.md` says so

## Phase 3: Performance and Comparisons

- [ ] P3-01: Benchmark onboarding clarity and rule compliance between Sanskrit (`vedas/`), Middle-earth (`mellon/`), and Valley-Girl (`totally/`) editions
- [ ] P3-02: Measure reduction in silent guessing under `INV-009` and prior projection under `INV-010`

## Phase 4: Texting the Local Bestie

- [x] P4-01: Add optional local-model delegation (`tools/local_model.py`, `AGENTS.md` rules, `D-005`), requested by the maintainer (2026-12-23)
- [x] P4-02: Compare `qwen4` with `gemma4:12b` on the same seven tasks, and confirm that a real model unloads after a minute idle. `gemma4:12b`: 6 of 7, 1 to 14 s each. `qwen4`: 6 of 7, 1 to 135 s, one timeout at 170 s. `gemma4:12b` unloaded after 61 s (one run each, 16 GB GPU, 30 GB RAM, 2026-12-23)

**What P4-01 taught:** The bestie saves context only when they read the file themselves; their word stays `[VIBE_CHECK]` until checked.
