# Changelog (The Red Book)

Chronological record of notable evolutions in **Mellon**.
Format: newest release first.

---

## Unreleased

- `tools/check_mellon.py` checks imports in JavaScript, TypeScript, Go, and Rust files that an invariant limits to standard modules, and warns about an import it cannot trace (`D-013`).
- `tools/check_mellon.py` also checks cited invariants and marked limits in JavaScript, TypeScript, Go, Rust, Java, C, C++, C#, Ruby, and shell. It now skips folders named `build`, `dist`, `target`, and `vendor` (`D-012`).
- `tools/check_mellon.py --record -- COMMAND` runs a command and keeps a receipt in `docs/receipts.jsonl`. The checker fails when a claim in the handoff contradicts its receipt, and warns when an observed command has no receipt or an old one (`D-011`).
- `INV-001` also names `tools/local_model.py`, so the checker fails if that script imports anything outside the standard library.
- `tools/check_mellon.py` compares Python code with `docs/INVARIANTS.md`. It fails on an undefined invariant in a comment or docstring, a marked constant whose number the invariant does not state, a missing or unreadable file named under **Enforcement**, or a forbidden import (`D-010`).
- Settled where brevity applies: the 25-word limit covers a decision's proposition, and the detail readers need goes in its other fields, `AGENTS.md`, or `ARCHITECTURE.md` (`D-009`).
- `tools/check_mellon.py` also warns when a decision's proposition is mostly filler or repetition, measured by token entropy, even under 25 words (`D-008`).
- `tools/check_mellon.py` warns when a decision's proposition reaches 25 words. The warning gets louder the longer the wording survives, and never fails the check (`D-007`).
- Made resuming work the same for any model: `GEMINI.md` points Gemini CLI at `AGENTS.md`, the handoff has fields for the current objective and the decisions in force, and `tools/check_mellon.py` warns when `AGENTS.md` passes 24,000 bytes, where Antigravity cuts it off.
- Raised the handoff cap from 80 to 100 lines. `tools/check_mellon.py` now fails, where it only warned, on a longer current state, more than 10 logged sessions, or a `What works` bullet with no Proof Badge, a check that never ran before (`D-006`).
- Added optional local-model delegation: rules in [`AGENTS.md`](../AGENTS.md) and a helper in [`tools/local_model.py`](../tools/local_model.py) that hands small reading tasks to Ollama (`D-005`).
- Established `mellon/` as the plain-English and Middle-earth sibling edition of [Vedas](../../vedas/README.md) and [The Manifold](../../README.md) (`D-001`).
- Codified the Ten Elder Runes (`INV-001` through `INV-010`) in [`docs/INVARIANTS.md`](INVARIANTS.md), including *The Council of Elrond* (`INV-009`: ask clarifying questions, never guess) and *Ban Saruman's Voice* (`INV-010`: no prior projection).
- Formalized Ranger Proof Badges (`[OBSERVED]`, `[DEDUCED]`, `[CONTRACT]`, `[HYPOTHESIS]`, `[UNTESTED]`).
- Added the full Plain-English / Middle-earth / Vedic translation glossary in [`docs/GLOSSARY.md`](GLOSSARY.md).
- Authored the Palantír Linter in [`tools/check_mellon.py`](../tools/check_mellon.py) and the interactive Field Manual in [`index.html`](../index.html).
