# Handoff: developing the Manifold itself

Read this first when working on this repository. It records where the Manifold's own development stands.

`docs/HANDOFF.md` is a blank form that ships to adopters; keep it blank. This folder is not part of the template:
delete `dev/` when adopting the Manifold for another project.

Same rules as the form: "Current state" is rewritten and stays under 100 lines; the session log is appended, newest
first, ten entries at most. `tools/check_docs.py` does not read this file, so its links and limits are checked by hand.

---

## Current state

_Last updated: 2026-12-31, session 2, on `main` after `4b27fd1`._

**Session owner:** none.

**Current objective:** Phase 3 benchmarks, stage 1 of [the plan](BENCHMARK-PLAN.md). The standing
goal is that any model, including small ones, can resume from the documents alone.

**Decisions in force:** see "Decisions about this repository" below.

**Where things stand:** The root template and its three editions (`vedas/`, `mellon/`, `totally/`) are complete and
pass their checkers in template mode. The latest work (2026-12-31) lets any model resume from the documents, and warns
about long or padded decisions in the three editions. Their checkers also compare code in eleven languages with the
invariants, and handoff claims with recorded test runs. The READMEs and field manuals describe all of it. The biggest
gap is evidence: the benchmark for the edition roadmaps' Phase 3 is built, and no scored run has been made. The READMEs
and field manuals say so.

**Verified** (2026-12-31, on `f7a405a` plus the import check for Node, Go, and Rust, Linux)

| Command | Result |
| --- | --- |
| `python3 tools/check_docs.py --template` | 0 errors, 0 warnings, 13 files |
| `python3 tools/check_vedas.py --template`, from `vedas/` | 0 errors, 0 warnings, 15 files |
| `python3 tools/check_mellon.py --template`, from `mellon/` | 0 errors, 0 warnings, 15 files |
| `python3 tools/check_totally.py --template`, from `totally/` | 0 errors, 0 warnings, 15 files |
| `cmp` of `tools/local_model.py` against each edition's copy | identical |
| Density and entropy test on scratch copies, 16 cases in each of 3 editions (script not kept) | 48 of 48 |
| Code-contract test on scratch copies, 27 cases in each of 3 editions (script not kept) | 81 of 81 |
| Added-language test on scratch copies, 414 cases in each of 3 editions (script not kept) | 1,242 of 1,242 |
| Comment scanner against Pygments 2.21.1 on 2,760 installed source files | 173 of 127,096 comment lines differ |
| Import test on scratch copies, 109 cases in each of 3 editions (script not kept) | 327 of 327 |
| Import readers against Node's own parser (4,727 files) and `Cargo.toml` (418 crates) | no wrong outside import found |
| Receipts test on scratch copies, 51 cases in each of 3 editions (script not kept) | 153 of 153 |
| `--record` with real `unittest`, `node --test`, and `cargo test` runs, in a scratch copy of Vedas | honest claims pass, false ones fail |
| The three edition checkers on Python 3.10, 3.12, 3.14, and 3.15 | 0 errors, 0 warnings |
| Resume from this file alone, one run each: `gemma4:12b`, `llama3.1:8b` | both named the right next step |
| `python3 -m unittest test_benchmarks`, from `dev/benchmarks/` | 27 passed, without a model |

**Not verified**
- Whether any edition changes what a model does. The benchmark is built; only trial answers exist, and are not kept.
- `GEMINI.md` has not been tried in Gemini CLI, which is not installed on the maintainer's machine. It follows the
  documented `@./file.md` import syntax.
- Resuming has not been tried in Codex, Antigravity, or with a Gemini model; only with the two local models above.
- The four field manuals were checked in the desktop app's browser at 375 pixels and desktop widths, not on a real phone
  or in other browsers.
- No CI configuration exists in `.github/`; the checks run only when someone runs them.

**Gotchas**
- The root documents contain `{{placeholders}}` on purpose. Without `--template`, every checker reports them as
  errors.
- Each edition has its own roadmap, decisions, and handoff. IDs such as `P2-01` and `D-005` mean different things in
  different editions; name the edition when citing one.
- `tools/local_model.py` exists in four identical copies. Change all four together. The word-density,
  token-entropy, code-contract, and receipts code is identical in the three edition checkers. Change those together too.
- Word density counts only the `Proposition` line of a decision, and its age comes from the `Decisions:` lines in the
  session log. A decision missing from the log never gets louder.
- The root checker warns about an over-long handoff; the edition checkers fail (`D-006` in each edition).
- Limits and file counts are repeated in the READMEs and field manuals. Search for the old value after changing one.
- Known fault, not fixed: line 49 of `AGENTS.md` in each edition shows `{{...}}` as an example. Without `--template`,
  that edition's own checker reports it as a leftover blank, so an adopter cannot get a clean run. A benchmark test
  found it.
- The local branch `feature/local-models` is fully contained in `main`.

## Next steps (in order)

1. Open this repository in Codex and in Antigravity, ask each for the next step, and record whether it reads this file.

Later, from the edition roadmaps; the maintainer has not set an order:

2. Phase 3 in each edition: benchmarks and comparisons. [BENCHMARK-PLAN.md](BENCHMARK-PLAN.md) describes one set
   of runs for all three. Stage 1 is built in [benchmarks/](benchmarks/README.md). The
   maintainer approved [the task list](benchmarks/TASKS.md) on 2026-12-31. The
   maintainer started the pilot on 2027-01-01 (2 repeats, about 1.6 hours). It writes to
   `dev/benchmarks/results/pilot.jsonl`, and the same `run.py` command continues it after a stop.

## Open questions for the maintainer

None.

## Decisions about this repository

- **2026-12-31: The Manifold's own state lives in `dev/HANDOFF.md`.** The root `docs/` files must stay blank for
  adopters. The pointer in `docs/HANDOFF.md` is written as a placeholder, so the checker reports it to any adopter who
  leaves it in.
- **2026-12-31: The Manifold does not depend on any agent's own memory.** Maintainer's requirement: Gemini and less
  capable models must be able to resume. The handoff carries the objective, decisions, verified work, outstanding
  issues, and next step.
- **2026-12-31: `GEMINI.md` is a one-line import, not a copy.** Gemini CLI loads only `GEMINI.md` by default.
  Antigravity reads `AGENTS.md` itself and treats a plain `@file` as a path, so the rules are not loaded twice.
- **2026-12-31: Word density warns and never fails.** Maintainer's choice. The volume follows extra words times
  sessions survived; `D-007` in each edition has the details. The root checker has no such rule.
- **2026-12-31: Token entropy is in all three editions.** It started in Vedas; the maintainer asked for it in Mellon and
  Totally. `D-008` in each edition has the details. The root checker stays without it.
- **2026-12-31: Brevity covers propositions only.** This resolves `T-001` in all three editions, at the maintainer's
  request. Detail that readers need goes elsewhere; `D-009` in each edition has the details.
- **2026-12-31: The edition checkers compare Python code with the invariants.** This is `P2-02`; `D-010` in each edition
  has the details and limits. The maintainer approved adding `tools/local_model.py` to `INV-001` in each edition. The
  root checker still reads only documents, because the root has no `INVARIANTS.md`.
- **2026-12-31: Other languages are scanned with patterns, never parsed.** This is `P2-05`; `D-012` in each edition has
  the details and blind spots. A parser would add a dependency.
- **2026-12-31: Imports are checked in Node, Go, and Rust, and an untraceable one warns.** This is `P2-06`; `D-013` in
  each edition has the details and blind spots.
- **2026-12-31: The edition checkers compare handoff claims with recorded runs.** This is `P2-03`; `D-011` in each
  edition has the details. The root checker does not, because the root handoff form has no proof tags.
- **2026-12-31: No memory MCP server.** It would hold a second copy of what the handoff, roadmap, and decisions
  already own, outside version control and the checker, and would add setup to a template that promises none.
  Switching between Claude, Codex, and Antigravity does not change this: all three read the same files, and a server
  would need setting up in each. Reconsider for a read-only view across several repositories, or for a client that
  cannot read files.

## Session log

### Session 2: 2026-12-31: Resuming with any model, and word density

**Contributor:** Gordon and Claude
**Goal:** Let Gemini and smaller models resume without the earlier conversation.
**Changed:** Added `GEMINI.md` to all four editions; added objective and decision fields to the handoff forms; all four
checkers warn when `AGENTS.md` passes 24,000 bytes; updated the READMEs, repository maps, and two field manuals. Added
the word-density warning to the three editions (`P2-01`, `D-007`), and shortened `D-004` in Mellon and Totally to fit it.
**Verified:** The commands in the table above, and the resume trial.
**Update, same session:** Added token entropy to Vedas (`P2-04`, `D-008`), after the rest was pushed as `c52fc82`. Then
brought it to Mellon and Totally, and updated the READMEs, `TESTING.md` files, and all four field manuals. Fixed the
Vedas copy command, which left out `ROADMAP.md` and the agent pointers, and sideways scrolling and squeezed step text
on the edition pages at phone width. After `934f745`, resolved `T-001` in all three editions (`D-009`).
After `5daee09`, added the code-contract check to all three (`P2-02`, `D-010`).
After `4b27fd1`, added the receipts check (`P2-03`, `D-011`) and put more languages on the roadmaps (`P2-05`, `P2-06`).
Then added ten languages to the code-contract check (`P2-05`, `D-012`).
After `f7a405a`, extended the import check to Node, Go, and Rust (`P2-06`, `D-013`).
Then planned Phase 3 and built its first stage in `dev/benchmarks/`, and added its status to the READMEs, edition
handoffs, and field manuals.
**Problems / surprises:** Antigravity cuts off a rules file over 24,000 bytes. The largest here is under 17 KB.
**Next session should start with:** Next step 1.

### Session 1: 2026-12-31: Live handoff

**Contributor:** Gordon and Claude
**Goal:** Let a new session see where the Manifold's own development stands.
**Changed:** Added this file; added a pointer in `docs/HANDOFF.md`; told adopters in `README.md` to delete `dev/`.
**Verified:** The commands in the table above.
**Corrections:** None.
**Next session should start with:** The open questions above, or whatever the maintainer asks for.

Earlier work has no entries here. See `git log` and the session logs in the edition handoffs.
