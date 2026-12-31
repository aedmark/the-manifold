# The Watchfire Log: Session Handoff

Read this first upon entering a session. Rewrite the top half whenever current state changes or work pauses.
"Current state" is strictly bounded by the **Mithril limit** (maximum **100 lines**, `INV-005`).
Claims must be qualified with explicit **Proof Badges** (`INV-003`):
`[OBSERVED]` (direct test/run), `[DEDUCED]` (logical invariant), `[CONTRACT]` (maintainer decree), `[HYPOTHESIS]` (unproven theory), `[UNTESTED]` (uncharted boundary).

Protocol: [AGENTS.md](../AGENTS.md). Elder Runes: [INVARIANTS.md](INVARIANTS.md). Roadmap: [ROADMAP.md](../ROADMAP.md).
Architecture: [ARCHITECTURE.md](ARCHITECTURE.md). Decisions: [DECISIONS.md](DECISIONS.md). Tests: [TESTING.md](TESTING.md). Glossary: [GLOSSARY.md](GLOSSARY.md).

---

## Current state

Last updated: 2026-12-31, session 3, on `main`: Added word-density and token-entropy warnings (`D-007`, `D-008`, P2-01, P2-04) and support for resuming with any model. Resolved the brevity-against-onboarding tension (`D-009`). The checker now compares code with the invariants, in Python (`D-010`, P2-02) and ten more languages (`D-012`, P2-05), with imports checked in Python, Node, Go, and Rust (`D-013`, P2-06), and claims here with recorded runs (`D-011`, P2-03).

**Session owner:** {{agent or tool}}, on `main`, since 2026-11-08. {{What is yours until the next handoff; delete this line when no session is live.}}

**Current objective:** {{one sentence: the outcome being worked toward, with its roadmap ID, or "none".}}

**Decisions in force for this work:** {{IDs with the reason in a few words; the full record is in DECISIONS.md.}}

**Where things stand:**
Mellon is established in `mellon/` with all 10 Elder Runes (`INV-001` through `INV-010`), Proof Badges, the 5-stage Fellowship Quest Loop, hermeneutic inquiry safeguards (*Ban Saruman's Voice*, *Council of Elrond*, *Doors of Durin*, *Turn Back at Caradhras*, *"You Shall Not Pass!"*), the Palantír Linter (`tools/check_mellon.py`), and the interactive Field Manual (`index.html`).

**Verified:**
| Suite | Result | Proof Badge |
| :--- | :--- | :--- |
| `python3 tools/check_mellon.py --template` | 0 errors, 0 warnings | `[OBSERVED]` |
| Density and entropy warnings on scratch copies: every level, superseded, exit code (2026-12-31, script not kept) | 16/16 | `[OBSERVED]` |
| Code contracts on scratch copies: each planted defect caught, each lookalike left alone, and the old checker missed every defect (2026-12-31, script not kept) | 27/27 | `[OBSERVED]` |
| Ten more languages on scratch copies: each planted defect caught, each lookalike left alone, and the old checker missed every defect (2026-12-31, script not kept) | 414/414 | `[OBSERVED]` |
| Comment lines in 2,760 installed source files, compared with Pygments 2.21.1 (2026-12-31, script not kept) | 173 of 127,096 lines differ; those read were Pygments' own errors or different labels (preprocessor lines, script headers), except one zsh pattern | `[OBSERVED]` |
| Imports in Node, Go, and Rust on scratch copies: each planted defect caught, each lookalike left alone, and the old checker missed every outside import (2026-12-31, script not kept) | 109/109 | `[OBSERVED]` |
| Imports found in 2,999 installed JavaScript files and 1,728 TypeScript files, compared with the parser inside Node 22 (2026-12-31, script not kept) | no difference | `[OBSERVED]` |
| Outside crates reported in 5,010 files of 418 installed Rust crates, compared with each `Cargo.toml` (2026-12-31, script not kept) | none reported that is not listed; the 21 crates with a listed name not reported were read, and use it only as part of another path or as a renamed standard crate | `[OBSERVED]` |
| Receipts on scratch copies: claims, honest failures, seven test tools' output, and `--record` itself (2026-12-31, script not kept) | 51/51 | `[OBSERVED]` |
| `tools/check_mellon.py --template` on Python 3.10, 3.12, 3.14, and 3.15 | 0 errors, 0 warnings | `[OBSERVED]` |
| `tools/local_model.py` against a fake server (test script not kept) | 8/8 | `[OBSERVED]` |
| `tools/local_model.py` with real models, seven tasks, one run each, from the root Manifold | `gemma4:12b` 6/7 (one wrong list); `qwen4` 6/7 (one timeout) | `[OBSERVED]` |

**What works:**
- **Mellon Contract Suite** (`INV-001` - `INV-010` in [`INVARIANTS.md`](INVARIANTS.md)): `[OBSERVED]` Complete 3-tier lore architecture (Elder Runes, Red Book, Watchfire Log).
- **The Palantír Linter** ([`tools/check_mellon.py`](../tools/check_mellon.py)): `[OBSERVED]` Enforces placeholder checks, ID uniqueness, reciprocal invariant links, Proof Badges, 100-line Watchfire cap, and zero em dashes.
- **The Shire-folk** ([`tools/local_model.py`](../tools/local_model.py)): `[OBSERVED]` Lists local Ollama models and runs one task over named files; reports a missing server with exit code 3.
- **Plain-English & Middle-earth Lexicon** ([`GLOSSARY.md`](GLOSSARY.md)): `[CONTRACT]` Maps every Vedic concept to plain English and Lord of the Rings tropes.

**Not verified (`[UNTESTED]` boundaries):**
- Live multi-agent concurrent edits on the same branch.
- Receipts from pytest, Jest, Maven, or Go; `unittest`, `node --test`, and `cargo test` were recorded for real, the first two failing on purpose.
- Go, Java, Ruby, C#, and JSX beyond the planted cases: 1, 4, 14, 16, and 1 installed files were available to compare.
- Go imports beyond planted cases; no Go projects or tools were available.
- Code contracts in a real adopted project; only this edition's own tools and planted files were checked.
- Token entropy on propositions people wrote carelessly; the padded trials were written by hand or by one local model.
- `tools/local_model.py` on another machine, another Ollama version (tried on 0.40.23), or with a real cloud-hosted model.
- Comparison with the other editions (`P3-01`) and the effect on silent guessing (`P3-02`); the shared benchmark is built in the Manifold's `dev/benchmarks/` and has not been run.

**Gotchas for the next session:**
- Run `python3 tools/check_mellon.py --template` while template placeholders exist, or without `--template` in an adopted project.
- Never write an untagged bullet in "What works"; every bullet requires a Proof Badge (`INV-003`).

## Next steps (in order)

1. P3-01: Compare onboarding speed and rule compliance with `vedas/` across agent sessions
2. P3-02: Measure the reduction in silent guessing

## Open questions for maintainers

None.

---

## Session log

### Session 3: 2026-12-31: Word Density and Any-Model Resume

**Contributor:** Gordon & Claude
**Goal:** Warn about dense propositions, louder over time, and let any model resume from the documents.
**Done:** P2-01, P2-02, P2-03, P2-04, P2-05, P2-06
**Changed:** `tools/check_mellon.py`; added `GEMINI.md` and handoff fields for the objective and the decisions in force.
**Decisions:** D-007, D-008, D-009, D-010, D-011, D-012, D-013
**Verified:** `tools/check_mellon.py --template` passed with 0 errors and 0 warnings; every warning level triggered on a scratch copy (`[OBSERVED]`).
**Not verified:** `GEMINI.md` in Gemini CLI.

### Session 2: 2026-12-23: Optional Local Models

**Contributor:** Gordon & Claude
**Goal:** Let a cloud agent hand small reading tasks to local models and spend fewer paid tokens.
**Done:** P4-01, P4-02
**Changed:** Added `tools/local_model.py` (identical in every edition); updated `AGENTS.md`, `README.md`, `docs/SECURITY.md`, `docs/GLOSSARY.md`, and `index.html`.
**Decisions:** D-005, D-006
**Verified:** `tools/check_mellon.py --template` passed with 0 errors and 0 warnings; model trials in P4-02 (`[OBSERVED]`).
**Also changed:** `tools/check_mellon.py` fails on a broken handoff limit or a missing Proof Badge; the line cap in `INV-005` went from 80 to 100 at the maintainer's request.
**Problems / surprises:** `qwen4` does not fit in GPU memory; its weights were re-read from disk when RAM was short, so equal tasks took 3 s and 135 s.

### Session 1: 2026-11-08: Founding of Mellon (Plain-English & Middle-earth Edition)

**Contributor:** Gordon & Gemini
**Goal:** Create a plain-English, Middle-earth themed sibling of Vedas in `mellon/` with lower barrier to entry and identical mechanical rigor.
**Done:** P1-01, P1-02, P1-03, P1-04, P1-05
**Changed:** Created `mellon/` contract suite, `docs/GLOSSARY.md`, `tools/check_mellon.py`, and the interactive Field Manual (`index.html`, `site.css`, `site.js`).
**Decisions:** D-001, D-002, D-003, D-004
**Verified:** `python3 tools/check_mellon.py --template` passed with 0 errors and 0 warnings (`[OBSERVED]`).
