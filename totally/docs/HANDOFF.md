# The Group Chat: Session Handoff

Read this first upon entering a session. Rewrite the top half whenever current state changes or work pauses.
"Current state" is strictly bounded by the **Group Chat limit** (maximum **100 lines**, `INV-005`).
Claims must be qualified with explicit **Receipt Tags** (`INV-003`):
`[SAW_IT_MYSELF]` (direct test/run), `[OBVIOUSLY]` (logical invariant), `[GOSPEL]` (maintainer decree), `[VIBE_CHECK]` (unproven theory), `[NO_RECEIPTS]` (uncharted boundary).

Protocol: [AGENTS.md](../AGENTS.md). The Non-Negotiables: [INVARIANTS.md](INVARIANTS.md). Roadmap: [ROADMAP.md](../ROADMAP.md).
Architecture: [ARCHITECTURE.md](ARCHITECTURE.md). Decisions: [DECISIONS.md](DECISIONS.md). Tests: [TESTING.md](TESTING.md). Glossary: [GLOSSARY.md](GLOSSARY.md).

---

## Current state

Last updated: 2026-12-31, session 3, on `main`: Added word-density and token-entropy warnings (`D-007`, `D-008`, P2-01, P2-04) and support for resuming with any model. Resolved the brevity-against-onboarding tension (`D-009`). The checker now compares code with the invariants, in Python (`D-010`, P2-02) and ten more languages (`D-012`, P2-05), with imports checked in Python, Node, Go, and Rust (`D-013`, P2-06), and claims here with recorded runs (`D-011`, P2-03).

**Session owner:** {{agent or tool}}, on `main`, since 2026-11-08. {{What is yours until the next handoff; delete this line when no session is live.}}

**Current objective:** {{one sentence: the outcome being worked toward, with its roadmap ID, or "none".}}

**Decisions in force for this work:** {{IDs with the reason in a few words; the full record is in DECISIONS.md.}}

**Where things stand:**
Totally is established in `totally/` with all 10 Non-Negotiables (`INV-001` through `INV-010`), Receipt Tags, the 5-stage Agent Routine, hermeneutic inquiry safeguards (*Drop the Assumptions*, *Ask First, Don't Guess*, *Why Is This Even Here?*, *Hit Pause & Regroup*, *Catch the Red Flag*), the Vibe Linter (`tools/check_totally.py`), and the interactive Field Manual (`index.html`).

**Verified:**
| Suite | Result | Receipt Tag |
| :--- | :--- | :--- |
| `python3 tools/check_totally.py --template` | 0 errors, 0 warnings | `[SAW_IT_MYSELF]` |
| Density and entropy warnings on scratch copies: every level, superseded, exit code (2026-12-31, script not kept) | 16/16 | `[SAW_IT_MYSELF]` |
| Code contracts on scratch copies: each planted defect caught, each lookalike left alone, and the old checker missed every defect (2026-12-31, script not kept) | 27/27 | `[SAW_IT_MYSELF]` |
| Ten more languages on scratch copies: each planted defect caught, each lookalike left alone, and the old checker missed every defect (2026-12-31, script not kept) | 414/414 | `[SAW_IT_MYSELF]` |
| Comment lines in 2,760 installed source files, compared with Pygments 2.21.1 (2026-12-31, script not kept) | 173 of 127,096 lines differ; those read were Pygments' own errors or different labels (preprocessor lines, script headers), except one zsh pattern | `[SAW_IT_MYSELF]` |
| Imports in Node, Go, and Rust on scratch copies: each planted defect caught, each lookalike left alone, and the old checker missed every outside import (2026-12-31, script not kept) | 109/109 | `[SAW_IT_MYSELF]` |
| Imports found in 2,999 installed JavaScript files and 1,728 TypeScript files, compared with the parser inside Node 22 (2026-12-31, script not kept) | no difference | `[SAW_IT_MYSELF]` |
| Outside crates reported in 5,010 files of 418 installed Rust crates, compared with each `Cargo.toml` (2026-12-31, script not kept) | none reported that is not listed; the 21 crates with a listed name not reported were read, and use it only as part of another path or as a renamed standard crate | `[SAW_IT_MYSELF]` |
| Receipts on scratch copies: claims, honest failures, seven test tools' output, and `--record` itself (2026-12-31, script not kept) | 51/51 | `[SAW_IT_MYSELF]` |
| `tools/check_totally.py --template` on Python 3.10, 3.12, 3.14, and 3.15 | 0 errors, 0 warnings | `[SAW_IT_MYSELF]` |
| `tools/local_model.py` against a fake server (test script not kept) | 8/8 | `[SAW_IT_MYSELF]` |
| `tools/local_model.py` with real models, seven tasks, one run each, from the root Manifold | `gemma4:12b` 6/7 (one wrong list); `qwen4` 6/7 (one timeout) | `[SAW_IT_MYSELF]` |

**What works:**
- **Totally Contract Suite** (`INV-001` - `INV-010` in [`INVARIANTS.md`](INVARIANTS.md)): `[SAW_IT_MYSELF]` Complete 3-tier memory architecture (The Non-Negotiables, The Receipts, The Group Chat).
- **The Vibe Linter** ([`tools/check_totally.py`](../tools/check_totally.py)): `[SAW_IT_MYSELF]` Enforces placeholder checks, ID uniqueness, reciprocal links, Receipt Tags, 100-line Group Chat cap, and zero em dashes.
- **The Local Bestie** ([`tools/local_model.py`](../tools/local_model.py)): `[SAW_IT_MYSELF]` Lists local Ollama models and runs one task over named files; reports a missing server with exit code 3.
- **Valley-Girl Lexicon & Translation Guide** ([`GLOSSARY.md`](GLOSSARY.md)): `[GOSPEL]` Maps every core concept to Valley terms, Middle-earth lore, Vedic epistemology, and plain English.

**Not verified (`[NO_RECEIPTS]` boundaries):**
- Live multi-agent concurrent writes to the same repository branch.
- Receipts from pytest, Jest, Maven, or Go; `unittest`, `node --test`, and `cargo test` were recorded for real, the first two failing on purpose.
- Go, Java, Ruby, C#, and JSX beyond the planted cases: 1, 4, 14, 16, and 1 installed files were available to compare.
- Go imports beyond planted cases; no Go projects or tools were available.
- Code contracts in a real adopted project; only this edition's own tools and planted files were checked.
- Token entropy on propositions people wrote carelessly; the padded trials were written by hand or by one local model.
- `tools/local_model.py` on another machine, another Ollama version (tried on 0.40.23), or with a real cloud-hosted model.
- Comparison with the other editions (`P3-01`) and the effect on silent guessing (`P3-02`); the shared benchmark is built in the Manifold's `dev/benchmarks/` and has not been run.

**Gotchas for the next session:**
- Run `python3 tools/check_totally.py --template` while template placeholders exist, or without `--template` in an adopted project.
- Never write an untagged bullet in "What works"; every bullet requires a Receipt Tag (`INV-003`).

## Next steps (in order)

1. P3-01: Benchmark onboarding clarity and rule compliance against `vedas/` and `mellon/`
2. P3-02: Measure the reduction in silent guessing and prior projection

## Open questions for maintainers

None.

---

## Session log

### Session 3: 2026-12-31: Word Density and Any-Model Resume

**Contributor:** Gordon & Claude
**Goal:** Warn about dense propositions, louder over time, and let any model resume from the documents.
**Done:** P2-01, P2-02, P2-03, P2-04, P2-05, P2-06
**Changed:** `tools/check_totally.py`; added `GEMINI.md` and handoff fields for the objective and the decisions in force.
**Decisions:** D-007, D-008, D-009, D-010, D-011, D-012, D-013
**Verified:** `tools/check_totally.py --template` passed with 0 errors and 0 warnings; every warning level triggered on a scratch copy (`[SAW_IT_MYSELF]`).
**Not verified:** `GEMINI.md` in Gemini CLI.

### Session 2: 2026-12-23: Optional Local Models

**Contributor:** Gordon & Claude
**Goal:** Let a cloud agent hand small reading tasks to local models and spend fewer paid tokens.
**Done:** P4-01, P4-02
**Changed:** Added `tools/local_model.py` (identical in every edition); updated `AGENTS.md`, `README.md`, `docs/SECURITY.md`, `docs/GLOSSARY.md`, and `index.html`.
**Decisions:** D-005, D-006
**Verified:** `tools/check_totally.py --template` passed with 0 errors and 0 warnings; model trials in P4-02 (`[SAW_IT_MYSELF]`).
**Also changed:** `tools/check_totally.py` fails on a broken handoff limit or a missing Receipt Tag; the line cap in `INV-005` went from 80 to 100 at the maintainer's request.
**Problems / surprises:** `qwen4` does not fit in GPU memory; its weights were re-read from disk when RAM was short, so equal tasks took 3 s and 135 s.

### Session 1: 2026-11-08: Inception of Totally (Valley-Girl Edition)

**Contributor:** Gordon & Gemini
**Goal:** Create a Valley-Girl edition of The Manifold in `totally/` that makes strict epistemic discipline approachable, fun, and mechanically rock-solid.
**Done:** P1-01, P1-02, P1-03, P1-04, P1-05
**Changed:** Created `totally/` contract suite, `docs/GLOSSARY.md`, `tools/check_totally.py`, and the interactive Field Manual (`index.html`, `site.css`, `site.js`, `favicon.svg`).
**Decisions:** D-001, D-002, D-003, D-004
**Verified:** `python3 tools/check_totally.py --template` passed with 0 errors and 0 warnings (`[SAW_IT_MYSELF]`).
