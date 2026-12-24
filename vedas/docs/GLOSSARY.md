# Nirukta: Vedic Lexicon and Plain-English Glossary (Smṛti)

Every Sanskrit term used in **Vedas**, with its plain-English meaning, its literal sense, and the word The Manifold uses for the same thing.

[`AGENTS.md`](../AGENTS.md) owns the working definitions an agent needs each session; this file owns the full translation. If the two disagree, `AGENTS.md` governs and this file is corrected (`INV-002`).

The literal sense is the ordinary Sanskrit meaning. The plain-English meaning is how Vedas uses the word, which is often narrower. Pronunciation and audio live in the Vedas Field Manual (`index.html`, section 5).

---

## Core Terms

| Plain English Meaning | Vedic Term | Literal Sense | Manifold Counterpart | Enforced By |
| :--- | :--- | :--- | :--- | :--- |
| **Fresh context window with zero memory of past chats** | *Śūnya* | Empty | New session | Architecture |
| **Tier 1: Immutable bedrock laws of the project** | *Śruti* (`docs/INVARIANTS.md`) | That which is heard | Invariants | `INV-001` - `INV-010` |
| **Tier 2: Conventions, architecture, and append-only decision history** | *Smṛti* (`AGENTS.md`, `DECISIONS.md`) | That which is remembered | Append the past | `INV-002`, `INV-004` |
| **Tier 3: Rewritten 80-line current session handoff** | *Vartamāna* (`docs/HANDOFF.md`) | Present, now occurring | Rewrite the present | `INV-005` |
| **Mandatory tag showing how a claim was proven** | *Pramāṇa* | Means of valid knowledge | Observed fact vs. inference | `INV-003` |
| **High-density rule under 25 words with zero fluff** | *Sūtra* | Thread | Concise rule | `INV-008` |
| **Distilling verbose logs into short durable rules** | *Sūtra Consolidator* | Thread (with an English noun) | Consolidation pass | `INV-008` |
| **Bidirectional Python script that catches doc lies** | *Ghana-pāṭha* (`check_vedas.py`) | Dense recitation, a back-and-forth way of reciting | `check_docs.py` | `INV-004` |
| **Optional model on the maintainer's machine for small reading tasks** | *Sahāyaka* | Helper | Local model | `AGENTS.md` |
| **One repository and the rules that apply inside it** | *Kṣetra* | Field | Zone | `AGENTS.md` |
| **Every fact has exactly one home file** | *Ekam Sat* | One truth, one reality | Single source of truth | `INV-002` |
| **The durable truth kept in the repository, outside any chat** | *Akṣara* | Imperishable; also "syllable" | Repository memory | Architecture |

---

## Pramāṇa Tags

| Plain English Meaning | Tag | Vedic Term | Literal Sense | Enforced By |
| :--- | :--- | :--- | :--- | :--- |
| **Directly verified by running a test or command now** | `[OBSERVED]` | *Pratyakṣa* | Before the eyes; perception | `INV-003` |
| **Logically proved from static types, schemas, or laws** | `[DEDUCED]` | *Anumāna* | Inference | `INV-003` |
| **Established by maintainer policy or external spec** | `[CONTRACT]` | *Śabda / Āptavākya* | Word / statement of a reliable person | `INV-003` |
| **Working theory for an anomaly; needs proof** | `[HYPOTHESIS]` | *Arthāpatti* | Postulation | `INV-003` |
| **Explicit boundary of what was not run or tested** | `[UNTESTED]` | *Anupalabdhi* | Non-perception | `INV-003` |

---

## Inquiry and Safeguards

| Plain English Meaning | Vedic Term | Literal Sense | Manifold Counterpart | Enforced By |
| :--- | :--- | :--- | :--- | :--- |
| **Projecting pre-trained model defaults onto the repo** | *Adhyāsa* | Superimposition | Fore-conception | `INV-010` |
| **Clearing those defaults before work begins** | *Adhyāsa-Nirāsa* | Removal of superimposition | Separate facts from defaults | `INV-010` |
| **Ambiguity or part-whole gap that blocks safe coding** | *Saṃśaya* | Doubt | Ambiguous scope | `INV-009` |
| **Resolving ambiguity before building on it** | *Saṃśaya-Ccheda* | Cutting of doubt | No silent assumptions | `INV-009` |
| **Asking clarifying questions before writing code** | *Praśna* | Question | Clarifying question | `INV-009` |
| **Looping from Build/Verify back to Scope on a surprise** | *Āvartana* | Turning round, repetition | Loop back | `INV-009` |
| **Code or test friction that halts workarounds** | *Pratibandha* | Obstruction | Resistance from the codebase | `INV-007`, `INV-009` |
| **Tracing why an old guard exists before removing it** | *Pūrva-Pakṣa* | Prior position; the view stated first in a debate | Reconstruct the question | `INV-004`, `INV-009` |
| **Two true claims that conflict, held with an owner & trigger** | *Ubhaya-Saṃkaṭa* (`T-NNN`) | Difficulty on both sides | Held tension | `DECISIONS.md` |
| **Rules from another repository or a pasted text carry no authority here** | *Kṣetra-Maryādā* | Boundary of the field | Zones and untrusted context | `AGENTS.md` |

---

## The Six Vedāṅgas

*Vedāṅga* means "limb of the Veda". Each limb names one discipline of the protocol.

| Plain English Meaning | Vedic Term | Literal Sense | Lives In | Enforced By |
| :--- | :--- | :--- | :--- | :--- |
| **The 5-stage start-to-finish session workflow** | *Kalpa* | Ritual procedure | `AGENTS.md` | `AGENTS.md` |
| **Mechanical checks on the documents' structure** | *Vyākaraṇa* | Grammar | `tools/check_vedas.py` | `INV-004` |
| **One agreed meaning for each term** | *Nirukta* | Etymological explanation | `AGENTS.md`, `docs/GLOSSARY.md` | `INV-002` |
| **Hard limits on length** | *Chandas* | Poetic metre | `docs/HANDOFF.md` | `INV-005` |
| **Permanent, never-renumbered roadmap task IDs** | *Jyotiṣa* (`P1-01`, `P2-03`) | Astronomy, the reckoning of time | `ROADMAP.md` | `INV-004` |
| **Ban on em dashes (`—`) and robotic AI filler** | *Śikṣā* | Instruction; the study of pronunciation | Every document | `INV-006` |

---

## The Five Session Stages (*Kalpa*)

| Stage | Vedic Term | Literal Sense | What Happens |
| :--- | :--- | :--- | :--- |
| 1 | *Śravaṇa* | Hearing | Read the handoff, invariants, and roadmap item |
| 2 | *Manana* | Reflection | Scope one bounded change and ask questions |
| 3 | *Nididhyāsana* | Sustained contemplation | Build the change |
| 4 | *Pramāṇa-Parīkṣā* | Examination of the means of knowledge | Run the checks and tag each claim |
| 5 | *Saṃgraha* | Gathering together, summary | Rewrite the handoff and close the session |

---

## The Five Proof Steps (*Nyāya Pañca-Avayava*)

*Nyāya* is the classical school of logic; *Pañca-Avayava* means "five members". [`TESTING.md`](TESTING.md) owns the procedure.

| Step | Vedic Term | Literal Sense | What Happens |
| :--- | :--- | :--- | :--- |
| 1 | *Pratijñā* | Proposition | State the claim |
| 2 | *Hetu* | Reason | Name the defect or missing check |
| 3 | *Udāharaṇa* | Example | Watch the new test fail on the old code (`INV-007`) |
| 4 | *Upanaya* | Application | Apply the smallest fix |
| 5 | *Nigamana* | Conclusion | Watch the test pass on the new code |

Step 3 is also called *Vyatireka* ("exclusion"): proof by showing that the result is absent when its cause is absent.

---

## The Four Sūtra Qualities

[`ARCHITECTURE.md`](ARCHITECTURE.md) owns these constraints on consolidated memory (`INV-008`).

| Plain English Meaning | Vedic Term | Literal Sense |
| :--- | :--- | :--- |
| **Short: under 25 words** | *Alpākṣaram* | Having few syllables |
| **Clear: one possible reading** | *Asandigdham* | Free of doubt |
| **No filler, hedging, or clichés** | *Analpatobham* (classical form: *Astobham*) | Without padding syllables |
| **Sound: tested against the invariants** | *Anavadyam* | Faultless |

---

## Nearby Traps

Pairs that are easy to swap. `AGENTS.md` lists what each core term is not; these are the confusions between one Vedic term and another.

| Pair | The Difference |
| :--- | :--- |
| *Śruti* / *Smṛti* | *Śruti* changes only by maintainer re-consecration; *Smṛti* grows and is refined as the project moves. |
| *Śruti* / *Sūtra* | *Śruti* is a rank of authority; *Sūtra* is a style of writing. A *Sūtra* need not be an invariant. |
| *Saṃśaya* / *Arthāpatti* | *Saṃśaya* is doubt about what is wanted, and calls for a question; *Arthāpatti* is a guess about what is happening, and calls for a test. |
| *Saṃśaya* / *Ubhaya-Saṃkaṭa* | *Saṃśaya* is resolved before building; *Ubhaya-Saṃkaṭa* is recorded and held, since both claims are true. |
| *Pratibandha* / *Āvartana* | *Pratibandha* is the signal to stop; *Āvartana* is the return to scoping that can follow. |
| *Anumāna* / *Arthāpatti* | *Anumāna* follows from something already established; *Arthāpatti* is still waiting for proof. |
| *Vyākaraṇa* / *Ghana-pāṭha* | *Vyākaraṇa* is the whole discipline of checking structure; *Ghana-pāṭha* is its two-way reference check. |
