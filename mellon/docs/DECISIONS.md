# Architectural Decisions (The Red Book)

Append-only record of consequential architectural choices.
Reversals supersede; they do not erase history. Each entry preserves the riddle of **The Doors of Durin** (the originating problem and rejected paths) so future sessions reconstruct why a gate was built before altering it.
Formulated in **Mithril Prose**: light as a feather, hard as dragon scales, zero filler.

Decisions: `D-NNN` in strict ascending order.
Held tensions: `T-NNN` in strict ascending order.
Open questions: `Q-NNN` in strict ascending order.

---

## D-001: Plain-English & Middle-earth Edition in Dedicated `mellon/` Directory
- **Elder Rune Link:** [`INV-001`](INVARIANTS.md), [`INV-002`](INVARIANTS.md)
- **Proposition:** Create `mellon/` alongside `vedas/` as a plain-English, Middle-earth themed edition rather than overwriting `vedas/`.
- **Alternatives:** Replace `vedas/` in place; add a runtime translation toggle inside `vedas/`.
- **Rationale:** Preserves the Sanskrit original for readers who want classical Indian epistemology while giving teams a zero-jargon, lore-friendly edition they can adopt or remix into their own theme.
- **Consequence:** Three parallel editions coexist in the repository (The Manifold root, `vedas/`, and `mellon/`).

---

## D-002: Three-Tier Lore Hierarchy (Elder Runes / Red Book / Watchfire Log)
- **Elder Rune Link:** [`INV-002`](INVARIANTS.md), [`INV-005`](INVARIANTS.md)
- **Proposition:** Separate repository truth into three speeds: immutable bedrock (`INVARIANTS.md`), append-only lore (`AGENTS.md`, `ARCHITECTURE.md`, `DECISIONS.md`), and an 80-line current handoff (`HANDOFF.md`).
- **Alternatives:** Binary rewrite-vs-append structure; single README diary.
- **Rationale:** Without a carved-in-stone tier (`INVARIANTS.md`), core project laws gradually erode across dozens of short agent sessions.
- **Consequence:** Editing `docs/INVARIANTS.md` requires explicit human maintainer approval.

---

## D-003: Mandatory Proof Badges on All Handoff Claims
- **Elder Rune Link:** [`INV-003`](INVARIANTS.md)
- **Proposition:** Require `[OBSERVED]`, `[DEDUCED]`, `[CONTRACT]`, `[HYPOTHESIS]`, or `[UNTESTED]` badges on every capability claim in `docs/HANDOFF.md`.
- **Alternatives:** Unstructured prose notes in `Not verified`.
- **Rationale:** Models routinely confuse plausible code with tested code; explicit badges stop unverified assumptions from masquerading as working features.
- **Consequence:** `tools/check_mellon.py` warns on any untagged bullet in `What works`.

---

## D-004: Hermeneutic Safeguards ("Speak, Friend, and Enter")
- **Elder Rune Link:** [`INV-004`](INVARIANTS.md), [`INV-007`](INVARIANTS.md), [`INV-009`](INVARIANTS.md), [`INV-010`](INVARIANTS.md)
- **Proposition:** Codify `INV-009` (ask, never guess), `INV-010` (drop model priors), *Turn Back at Caradhras*, *"You Shall Not Pass!"*, and *The Doors of Durin*.
- **Alternatives:** Rely solely on post-build handoff checks (`INV-003`).
- **Rationale:** Post-build checks catch bad claims after tokens are spent, whereas pre-build questioning and mid-build loopbacks prevent silent assumptions and workaround hacks before they happen.
- **Consequence:** Agents halt and ask clarifying questions whenever requirements, priors, tests, or historical constraints conflict.

---

## D-005: Optional Local Models ("Even the Smallest Person")
- **Elder Rune Link:** [`INV-001`](INVARIANTS.md), [`INV-003`](INVARIANTS.md)
- **Proposition:** Agents may hand small reading tasks to a local model through `tools/local_model.py`; every answer is `[HYPOTHESIS]` until the agent checks it.
- **Alternatives:** Prose instructions with raw `curl` calls; an agent-specific plugin; no delegation.
- **Rationale:** Tokens are saved only when file content bypasses the paid context, so the script reads the files. Trials on 2026-12-23 (P4-02) set the limits: vague prompts produced wrong lists, precise ones mostly right lists, and a model larger than GPU memory stalled for minutes.
- **Consequence:** `INV-001` holds: the script is standard-library only and nothing else depends on it. Ollama is optional, and only its API is supported.

---

## D-006: Handoff Limits Fail the Check, at 100 Lines
- **Elder Rune Link:** [`INV-003`](INVARIANTS.md), [`INV-005`](INVARIANTS.md)
- **Proposition:** `tools/check_mellon.py` exits 1 when "Current state" passes 100 lines, the session log passes 10 sessions, or a `What works` bullet lacks a Proof Badge.
- **Alternatives:** Keep warnings and soften the wording in `AGENTS.md`; fail at the original 80 lines.
- **Rationale:** `AGENTS.md` said the checker refuses these, but it only warned and passed. The tag check never ran at all, because it looked for a heading where the handoff has a bold label. The maintainer chose enforcement and raised the cap from 80 to 100 lines (2026-12-23), so a hard stop leaves more room.
- **Consequence:** Amends `INV-005` and the warning behavior under `D-003`; earlier records that say 80 lines stand as history. Projects over a limit fail until they trim or archive. The root Manifold uses the same 100-line cap, as a warning.

---

## D-007: Word Density Warns, and Gets Louder with Time
- **Elder Rune Link:** [`INV-008`](INVARIANTS.md), [`INV-005`](INVARIANTS.md)
- **Proposition:** `tools/check_mellon.py` warns, and never fails, on a `Proposition` of 25 words or more; the warning grows with extra words times sessions survived.
- **Alternatives:** Fail with exit 1; one fixed warning; a stored counter, which would grow with every run.
- **Rationale:** The maintainer chose nagging over blocking (2026-12-31). Dense wording costs words on every read, so cost sets the volume.
- **Consequence:** Rewording for length alone is not a reversal; git keeps the old text. `D-004` was shortened under this rule. `D-009` settles how this limit fits with onboarding detail.

---

## D-008: Token Entropy Finds Padding
- **Elder Rune Link:** [`INV-008`](INVARIANTS.md)
- **Proposition:** `tools/check_mellon.py` scores each `Proposition` by token entropy, counting all filler words as one symbol, and warns below 0.72 of the maximum.
- **Alternatives:** Word count alone; plain token entropy, which scored padded and tight rules alike.
- **Rationale:** Word count misses short padded rules. One filler symbol lets padding and repetition both lower the score. The code and floor come from Vedas.
- **Consequence:** English filler only; rules under 8 words are skipped. Volume and exit code follow `D-007`. Trial results are in P2-04.

---

## D-009: Brevity Binds the Proposition, Not the Explanation
- **Elder Rune Link:** [`INV-008`](INVARIANTS.md), [`INV-009`](INVARIANTS.md)
- **Proposition:** Keep each `Proposition` under 25 words; put needed detail in its other fields, `AGENTS.md`, or `ARCHITECTURE.md`. Never drop meaning to fit.
- **Alternatives:** Apply the limit to every document, which leaves newcomers guessing; drop the limit, which costs words on every read; keep holding both claims as a tension.
- **Rationale:** Resolves the held tension "Mithril Brevity vs. Self-Contained Onboarding" at the maintainer's request (2026-12-31). The claims govern different text: the density check reads only the `Proposition` line, and onboarding detail lives elsewhere.
- **Consequence:** Split a rule that cannot fit; until then, accept the `D-007` warning. The other text keeps its own limits: 100 lines for the handoff (`INV-005`) and 24,000 bytes for `AGENTS.md`.

---

## D-010: Code Is Checked Against the Invariants
- **Elder Rune Link:** [`INV-001`](INVARIANTS.md), [`INV-004`](INVARIANTS.md)
- **Proposition:** `tools/check_mellon.py` parses Python with `ast` and fails when code contradicts `docs/INVARIANTS.md` on cited IDs, marked constants, enforcement files, or allowed imports.
- **Alternatives:** A machine-readable contract block in `INVARIANTS.md`, which would mean editing protected text; plain text search, which cannot tell a citation from an invoice number; a parser for each language, which breaks `INV-001`.
- **Rationale:** `INVARIANTS.md` named this checker as the enforcer of rules its code never cited, and nothing compared the limits in the code with the limits in the rules. A comment on the constant ties the two together.
- **Consequence:** Python only at first; `D-012` adds other languages. Any language not listed there gets an existence check for files named under **Enforcement**. A constant passes if its number appears anywhere in the axiom, so swapping two limits of one invariant is missed. Agreement on names and numbers does not prove the code behaves as the axiom says. The maintainer approved naming `tools/local_model.py` under `INV-001` (2026-12-31), so its imports are checked too; a project that deletes the script must also remove it there. How to mark code is in [`TESTING.md`](TESTING.md).

---

## D-011: Claims Are Checked Against Recorded Runs
- **Elder Rune Link:** [`INV-003`](INVARIANTS.md), [`INV-007`](INVARIANTS.md)
- **Proposition:** `tools/check_mellon.py --record` stores each run's exit code and test counts; handoff claims contradicting them fail the check.
- **Alternatives:** Read whole test logs, which are large, differ by tool, and can hold secrets; run the tests from the checker, which would make a document check slow and unsafe; trust the tag alone.
- **Rationale:** `[OBSERVED]` was only a word: the checker saw that a tag was present, never whether a run backed it. A small receipt can be committed, so the next session can check the claim too.
- **Consequence:** A contradiction fails; a missing or old receipt warns. Receipts keep the command, exit code, date, and test-count lines only. They show what one machine recorded, and a person or agent can still write a false one by hand. Claims in free text that name no recorded command are not compared. The checker skips its own command, because running it is the proof.

---

## D-012: Other Languages Are Scanned, Not Parsed
- **Elder Rune Link:** [`INV-001`](INVARIANTS.md), [`INV-004`](INVARIANTS.md)
- **Proposition:** `tools/check_mellon.py` finds comments and marked constants outside Python with one pattern per language, never a parser.
- **Alternatives:** Tree-sitter or Pygments, which break `INV-001`; each language's own compiler, which must be installed and may run project code; plain text search, which mistakes strings for comments.
- **Rationale:** Citations and limits sit in comments and on single lines, so the checker only has to tell comments from strings. A table row per language keeps that small, and adding a language means adding a row.
- **Consequence:** JavaScript, TypeScript, Go, Rust, Java, C, C++, C#, Ruby, and shell are read. A marked constant is found only when its line ends with a plain number given to a name. A file with an unclosed comment or string gets a warning and is not checked. Folders named `build`, `dist`, `target`, and `vendor` are skipped, for Python too. Imports were checked in Python only until `D-013`. Known blind spots are in [`TESTING.md`](TESTING.md).

---

## D-013: Imports Are Checked in Node, Go, and Rust Too
- **Elder Rune Link:** [`INV-001`](INVARIANTS.md)
- **Proposition:** Files bound to standard modules are checked in Node, Go, and Rust; an import that cannot be traced warns instead of passing.
- **Alternatives:** Ask `node`, `go`, or `cargo` for the answer, which needs each one installed; read lock files, which list what a project installs and not what one file uses; treat every unknown name as a failure, which punishes path aliases.
- **Rationale:** In these languages the import itself shows where it leads. Node has a fixed list of modules, Go keeps dots out of the first part of standard paths, and Rust's standard library is a few crates.
- **Consequence:** Node's module list is written in the checker, so a new Node module fails until it is added, unless it is written with `node:`. Local files are followed, including other Go modules and crates in the repository. Java, C, C++, C#, Ruby, and shell imports are not checked, and naming such a file warns. Blind spots are in [`TESTING.md`](TESTING.md).

---

## Held tensions

Two true claims that do not fit together yet (**Two Watchtowers**). Keep both visible with an owner and a review trigger so an agent does not silently flatten one side to make a clean edit. Delete the entry when a decision resolves it or the world changes.

None.

---

## Open questions

### Q-001: Enforcement Level for Mithril Prose Word Count in Linter
- **Answered:** 2026-12-31, by the maintainer: warn, never fail, and get louder as dense wording persists (`D-007`).
- **Question:** Should propositions in `docs/DECISIONS.md` exceeding 25 words trigger hard errors (exit 1) or Mithril warnings (exit 0) in `check_mellon.py`?
- **Hypothesis:** Warnings (exit 0) keep fast iteration smooth while reserving hard errors (exit 1) for broken links, missing badges, or em dashes.
