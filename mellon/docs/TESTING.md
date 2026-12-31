# Verification and Testing Strategy (The Red Book)

Testing commands, coverage boundaries, known pitfalls, and proof limits.
Every suite explicitly defines its **Proof Badge boundary**: what it proves directly (`[OBSERVED]`), what it deduces logically (`[DEDUCED]`), and what it leaves in the Uncharted Wilds (`[UNTESTED]`).

---

## The 5-Step Ranger's Trial (With Sting's Blue Glow)

When fixing a bug or adding behavior, the agent follows the 5-step Ranger's Trial:

1. **The Claim (Proposition):** State the exact behavior or Elder Rune being asserted (`INV-001` through `INV-010`).
2. **The Root Cause (Track the Orc):** Identify the exact defect or missing check in the existing code.
3. **Sting's Blue Glow (Negative Proof, `INV-007`):** Run the new test against the pre-change codebase and watch it fail (glow blue like Bilbo's blade when Orcs are near). A test that passes on broken code is a dull blade and proves nothing.
4. **The Forge (Implementation):** Apply the minimal, surgical code change.
5. **The Clear Blade (Verification):** Run the test suite against the post-change codebase, observe clean passage, and mark the result `[OBSERVED]`.

If any test or contract blocks the change unexpectedly (**"You Shall Not Pass!"**), do not route around it with a silent fallback or weakened assertion (`INV-007`, `INV-009`); stop and ask the maintainer.

---

## Verification Commands

### 1. Document & Protocol Integrity Check (The Palantír Linter)
```bash
# Template self-check (allows {{placeholders}})
python3 tools/check_mellon.py --template

# Strict check for an active adopted repository
python3 tools/check_mellon.py
```

### 2. Proof Badge Boundaries

| Command / Suite | Proof Badge | What It Proves (`[OBSERVED]`) | What It Does NOT Prove (`[UNTESTED]`) | Enforced Elder Runes |
| :--- | :--- | :--- | :--- | :--- |
| `python3 tools/check_mellon.py --template` | `[OBSERVED]` | Document structure is valid; links resolve; IDs and Proof Badges match; zero em dashes. Python code agrees with the invariants it cites (section 3). Warnings mark long or padded propositions. | Does not prove that application code compiles or passes runtime tests, or that an unflagged proposition is well written. | `INV-001` through `INV-010` |
| Code Unit Tests (`{{unit_cmd}}`) | `[OBSERVED]` | Deterministic functions match expected inputs and outputs. | Does not prove UI layout on real devices or concurrency under load. | `INV-007`, `INV-008` |
| Type / Schema Check (`{{type_cmd}}`) | `[DEDUCED]` | Static types and interfaces conform to declared contracts. | Does not prove absence of business-logic bugs. | `INV-002`, `INV-007` |

### 3. Code Contracts (`D-010`)

The checker reads every Python file in the repository, except hidden folders, virtual environments, and installed packages. It never runs the code.

| To tie code to an invariant | Write | The checker then |
| :--- | :--- | :--- |
| Cite it | `# INV-003` in a comment or docstring | Fails if that invariant is not defined |
| Mark a limit | `CURRENT_STATE_LINES = 100  # INV-005`, on the same line | Fails if the axiom states numbers and `100` is not one of them |
| Name an enforcer | The file's path in backticks under the invariant's **Enforcement** | Fails if the file is missing or Python cannot read it; warns if it never cites the invariant |
| Forbid packages | "imports only" standard library modules, in the same **Enforcement** line | Fails if that file, or a local module it uses, imports anything else (Python 3.10 or newer) |

Write the number in the same form in both places: the checker does not match `10` with "ten", or `0.5` with "50%". To cite an invariant without comparing a number, put the comment on its own line. Imports made by name at run time, such as `importlib.import_module("x")`, are not seen.

---

## Before Any Run

What has to be true before a test or live run means anything, and what keeps a run from harming the host machine.

- **Clean state:** `{{the reset command, e.g. sh reset.sh}}`. Tests and runs read saved state or logs; leftovers from an earlier run can pass or fail a test for the wrong reason. The reset command must never wipe caches that are expensive to rebuild ([`ARCHITECTURE.md`](ARCHITECTURE.md), "State and Caches").
- **Resource caps:** `{{e.g. systemd-run --user --scope -p MemoryMax=8G}}`. A runaway test or model loop can exhaust host memory and take down the session.
- **Required services:** `{{local model server, database, or dev server on port NNNN}}`, and how to verify they are listening before running tests.

---

## Runs That Vary (Nondeterministic & Model-Evaluated Suites)

Some results depend on factors outside deterministic code: a language model, network latency, or timing under load.

- **One run proves little:** Run nondeterministic suites several times and record the tally with the date and model (`"6/7, 7/7, 5/7 on {{model}}, 2026-11-08"`).
- **Read the failure before blaming the code:** State in [`HANDOFF.md`](HANDOFF.md) whether a miss came from application code or the outside service.
- **Inject rare bad inputs directly:** To test how the code handles malformed replies or timeouts, inject them deterministically rather than rerunning until they happen by chance.
- **Test the judge before trusting its verdict:** Anything that scores output (an LLM-as-judge, a similarity metric, a rubric) gets known-answer controls first, including a deliberately bad case it must rank last (`INV-007`). A judge that fails its controls is not `[OBSERVED]` evidence; record the control results next to the verdict.

---

## Change-to-Check Matrix

| Changed area | Minimum checks | Additional evidence |
| :--- | :--- | :--- |
| Documentation only | `python3 tools/check_mellon.py` | Render or link check if relevant |
| Pure logic | `{{unit suite}}` | Property, fuzz, or Sting's Blue Glow check (`INV-007`) |
| User workflow | `{{unit plus end-to-end}}` | Manual accessibility or browser check |
| Schema, migration, or persistence | `{{migration and integration suites}}` | Backup and rollback rehearsal |
| Security boundary | `{{negative and abuse-case tests}}` | Targeted security review ([`SECURITY.md`](SECURITY.md)) |

---

## Manual Checks & Environment Recipes

- **Manual Checks (Before Release):** Record who checked what, where, and when in [`HANDOFF.md`](HANDOFF.md) (`{{e.g. open each app; type, save, reload; verify zero data loss across supported browsers}}`).
- **Environment Recipes:** How to provision test tools in each environment listed in [`../AGENTS.md`](../AGENTS.md) (`{{e.g. local virtual environment or headless browser setup}}`).

---

## Known Pitfalls

- **Untagged Watchfire Claims:** Claiming a feature works in `docs/HANDOFF.md` without running its test suite this session. Mitigation: tag with `[UNTESTED]` unless directly observed (`INV-003`).
- **Dull Blades (Tautological Tests):** Writing a test after the fix without verifying that it fails on the bug. Mitigation: enforce Sting's Blue Glow (`INV-007`).
- **Broken Palantír Links:** Renaming or removing an ID without updating documents that cite it. Mitigation: run `python3 tools/check_mellon.py` (`INV-004`).
- **Watchfire Overflow:** Letting `Current state` in `docs/HANDOFF.md` grow past 100 lines. Mitigation: distill old notes into Mithril Prose and archive expired session logs (`INV-005`, `INV-008`).
