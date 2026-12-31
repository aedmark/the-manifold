# System Architecture (Smṛti)

Describes the structural shape, interfaces, invariants, and failure modes of **Vedas**.
Current truth: if an architectural claim is no longer accurate, rewrite it; obsolete models belong in history.

---

## System Topology

Vedas establishes an epistemic memory boundary around the disposable AI agent context window:

```
                      ┌────────────────────────────┐
                      │    AI Context (Śūnya)      │
                      │  Empty, unconditioned,     │
                      │   ephemeral potentiality   │
                      └─────────────┬──────────────┘
                                    │ Projects from & Writes to
                                    ▼
       ┌─────────────────────────────────────────────────────────┐
       │                 VEDAS MEMORY MANIFOLD                   │
       ├─────────────────────────────────────────────────────────┤
       │  ŚRUTI LAYER (docs/INVARIANTS.md)                       │
       │  - Axioms INV-001 through INV-010                       │
       │  - Immutable foundational laws                          │
       ├─────────────────────────────────────────────────────────┤
       │  SMṚTI LAYER (AGENTS.md, ARCHITECTURE.md, DECISIONS.md) │
       │  - The Six Vedāṅgas (Protocol, Lexicon, Grammar...)     │
       │  - Sūtra ADRs (D-NNN) and Roadmap (P-NNN)               │
       ├─────────────────────────────────────────────────────────┤
       │  VARTAMĀNA LAYER (docs/HANDOFF.md)                      │
       │  - Ephemeral state qualified by Pramāṇa tags            │
       │  - Strict Chandas bound (<= 100 lines)                  │
       ├─────────────────────────────────────────────────────────┤
       │  VYĀKARAṆA LINTER (tools/check_vedas.py)                │
       │  - Ghana-pāṭha bidirectional reciprocal checker         │
       │  - Lexical firewall automated verification              │
       └─────────────────────────────────────────────────────────┘
```

---

## Component Boundaries and Ownership

1. **Śruti (Axiomatic Foundation):**
   - File: [`docs/INVARIANTS.md`](INVARIANTS.md)
   - Scope: System invariants (`INV-001` through `INV-010`).
   - Boundary: Never rewritten by autonomous agents without human re-consecration.

2. **Smṛti (Operational & Historical Governance):**
   - Files: [`../AGENTS.md`](../AGENTS.md), [`ARCHITECTURE.md`](ARCHITECTURE.md), [`DECISIONS.md`](DECISIONS.md), [`TESTING.md`](TESTING.md), [`SECURITY.md`](SECURITY.md), [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CHANGELOG.md`](CHANGELOG.md), [`GLOSSARY.md`](GLOSSARY.md).
   - Scope: Structural definitions, procedural rules, architectural decisions (`D-NNN`), open questions (`Q-NNN`), and Sūtra patterns.
   - Boundary: Append-only for decisions/changelogs; refined as architecture advances.

3. **Vartamāna (Immediate Operational State):**
   - File: [`docs/HANDOFF.md`](HANDOFF.md)
   - Scope: Current truth, verified tests, what works, unverified gaps, next steps, active session logs.
   - Boundary: Rewritten every session; limited to 100 lines (`INV-005`).

4. **Vyākaraṇa (Verification Engine):**
   - File: [`../tools/check_vedas.py`](../tools/check_vedas.py)
   - Scope: Python stdlib rule checker enforcing placeholder elimination, ID validity, reciprocal linking, lexical firewall (`INV-006`), Chandas bounds (`INV-005`), agreement between code and Śruti (`D-010`, `D-012`, `D-013`), and agreement between handoff claims and recorded runs (`D-011`).

---

## The Subconscious Sūtra Consolidator Pattern (INV-008)

Agentic systems accumulate episodic dialogue, tool outputs, and reflection logs during active turns. Left uncompressed, these records saturate context windows and dilute grounding.

The Sūtra Consolidator pattern acts as a subconscious REM cycle:
1. **Candidate Harvest:** Candidate memories or reflections are gathered during idle or sleep periods.
2. **Epistemic Distillation:** A model distills each candidate into a permanent Sūtra governed by four classical constraints:
   - *Alpākṣaram (Metrical Economy):* Strict token cap (under 25 words).
   - *Asandigdham (Clarity):* Explicit, non-conjectural declarative statements.
   - *Astobham (Anti-Fluff):* Stripped of conversational filler, hedging, and therapy clichés. In decisions, token entropy flags filler (`D-008`).
   - *Anavadyam (Soundness):* Tested against Śruti invariants and the Lexical Firewall (`INV-006`).
3. **Crystallization:** Accepted Sūtras are written to durable associative storage (e.g. `self/memory/sutra.*`) where they are vector-indexed or surfaced as high-density anchor tokens.

---

## Failure Modes and Epistemic Mitigations

| Failure Mode | Mechanism in Standard Agents | Vedic Epistemic Mitigation |
| :--- | :--- | :--- |
| **Cognitive Drift** | Nuanced rules in chat context fade as conversations lengthen. | **Śruti Contracts:** Invariants live in dedicated, immutable files outside the chat (`INV-001`, `INV-002`). |
| **Hallucinated Competence** | Agent assumes untested functions work because they look plausible. | **Pramāṇa Tagging:** Every capability assertion must explicitly state whether it is `[OBSERVED]` or `[UNTESTED]` (`INV-003`). |
| **Tautological Testing** | Tests written post-hoc that never failed on defective code. | **Negative Proof Grounding:** Mandatory proof of failure on pre-change code before accepting tests (`INV-007`). |
| **Semantic Inflation** | Documents balloon with conversational explanations and boilerplate. | **Sūtra Compression:** Minimal-syllable, high-density propositions save context tokens (`INV-008`). |
| **Sycophantic Cliché & Opener Rut** | Model defaults to formulaic validation ("That's a heavy...") and repetitive openers. | **Lexical Firewall & Rut Breaker:** Automated orthographic linter (`INV-006`) and consecutive opener variation rules. |
| **Dangling Intentions** | Tasks mentioned in handoffs are never tracked in roadmaps. | **Ghana-pāṭha Reciprocity:** `check_vedas.py` fails if a handoff step is not an active roadmap item (`INV-004`). |
| **Silent Assumption** | Agent guesses intent when requirements or edge cases are ambiguous. | **Saṃśaya & Praśna:** Agent halts during *Manana* to ask clarifying questions or log `Q-NNN` before building (`INV-009`). |
| **Prior Superimposition** | Agent projects training-distribution defaults (assumed build steps, packages, idioms) onto the repository. | **Adhyāsa-Nirāsa:** Agent audits priors during *Śravaṇa* and relies only on `[CONTRACT]` or `[OBSERVED]` conventions (`INV-010`). |
| **Linear Tunnel Vision** | Agent discovers a broken premise mid-build and patches locally to reach handoff, widening scope silently. | **Āvartana Loopback:** Agent halts during *Nididhyāsana* or *Pramāṇa* and returns to *Manana* to re-scope or issue *Praśna* (`INV-009`). |
| **Workaround Smoothing** | Agent papers over unexpected test, type, or contract resistance with silent fallbacks or weakened assertions. | **Pratibandha Stop-Trigger:** Agent halts on textual resistance and surfaces the contradiction via *Praśna* or `[HYPOTHESIS]` (`INV-007`, `INV-009`). |
| **Fence Demolition** | Agent deletes or refactors an unfamiliar guard or constraint without knowing what defect it prevented. | **Pūrva-Pakṣa Reconstruction:** Agent traces the originating `D-NNN` or `INV-NNN` (or asks *Praśna*) before altering a constraint (`INV-004`, `INV-009`). |

---

## Code Map & Interfaces

Where to look for each area of the project, its entry point, and the direction data moves across stable interfaces.

| Area | Where | Entry point | Talks to |
| :--- | :--- | :--- | :--- |
| `{{Parser}}` | `{{src/parse/}}` | `{{parse()}}` | `{{the model; nothing else}}` |
| `{{Storage}}` | `{{src/store/}}` | `{{open()}}` | `{{IndexedDB / database}}` |

```text
{{input}} -> {{validation}} -> {{domain operation}} -> {{persistence/output}}
```

| Interface | Producer | Consumer | Contract / compatibility |
| :--- | :--- | :--- | :--- |
| `{{event, API, file, function}}` | `{{component}}` | `{{component}}` | `{{schema, versioning, error semantics}}` |

---

## Dependencies

Everything the project needs that it did not write. Adding a new dependency requires maintainer approval and a record in the same session.

| Dependency | Version | For | Why this one (and not writing it) |
| :--- | :--- | :--- | :--- |
| `{{name}}` | `{{pinned version}}` | `{{what uses it}}` | `{{one line, or D-NNN}}` |

---

## State and Caches

Everything a run leaves on disk or in external stores, and what may delete it. Reset commands must never wipe expensive caches without warning.

| What | Where | Written by | Reset by | Committed? |
| :--- | :--- | :--- | :--- | :--- |
| `{{User data}}` | `{{path}}` | `{{the app}}` | `{{reset clears it}}` | `{{no, gitignored}}` |
| `{{Cached model runs}}` | `{{path}}` | `{{the harness}}` | `{{by hand only; reset must not touch it}}` | `{{no}}` |

---

## Claims vs. Code

Places where a doc, a name, or a comment says more than the code does, so nobody builds on an unverified claim. When a session encounters friction (*Pratibandha*) where the code contradicts a documented claim (or vice versa), record the mismatch here (`[HYPOTHESIS]`) and ask the maintainer (*Praśna*) rather than papering over the discrepancy in code (`INV-009`). Remove a row when the code catches up or the claim is corrected.

- `{{e.g. "physics/ suggests a simulation; it is a set of thresholds feeding prompt text."}}`
