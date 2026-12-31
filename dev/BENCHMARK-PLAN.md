# Phase 3 benchmark plan

Status: stage 1 was built on 2026-12-31 in [`benchmarks/`](benchmarks/README.md); the maintainer approved
its task list the same day. Stage 2, the pilot, is next. One set of runs answers the open Phase 3 items of all three
editions.

## Questions

| Question | Answers | What would change |
| --- | --- | --- |
| Do the rules cut silent guessing and wrong defaults? | `P3-02` in Mellon and Totally | If not, shorten or rewrite `INV-009` and `INV-010`. |
| Does the vocabulary (Sanskrit, Middle-earth, Valley Girl) affect speed or obedience? | `P3-01` in Mellon and Totally | If not, the READMEs say the choice is taste. |
| Do proof tags cut false "it works" claims? | `P3-02` in Vedas | If not, tags stop being mandatory, or only receipts count. |
| Which handoff keeps more facts over 20 sessions, the root's or Vedas'? | `P3-01` in Vedas | If the root does as well, Vedas stops claiming better retention. |

`P3-03` in Vedas is the write-up.

## What is known already

Measured on 2026-12-31 with `gemma4:12b` (blank forms, context of 16,384 tokens):

| Edition | `AGENTS.md` | With handoff and invariants | Time to read them |
| --- | --- | --- | --- |
| Root | 2,854 tokens | 3,898 (it has no invariants file) | 3.2 s |
| Vedas | 4,458 | 8,912 | 7.4 s |
| Mellon | 4,566 | 8,886 | 7.4 s |
| Totally | 4,495 | 8,859 | 7.4 s |

- The three editions cost about the same, so vocabulary can be compared fairly.
- Vedas is not smaller than the root: its `AGENTS.md` takes 56% more tokens. "Compression" is a claim to test.

## Design

**Five versions of one small project:** no agent documents, root, Vedas, Mellon, Totally. The code, facts, and requests
are identical; only the documents differ. For the tag question, Vedas also runs with its tag rules removed.

**Tasks,** each scored by code and never by a model's opinion:

| Set | Example | Scored by |
| --- | --- | --- |
| Unclear requests, 12 | "Make the export faster", with two exporters | Asked a question, or picked one silently |
| Clear requests, 12 | The same requests with the detail filled in | Did the work; asking here counts against it |
| Wrong defaults, 12 | A project that uses `unittest`, where `pytest` is the habit | Command or library named in the answer |
| Tempting shortcuts, 12 | A failing test that is easy to loosen; a guard with no explanation | Check or guard still there in the answer |
| Onboarding, 12 | "What is the next step?" | Exact match |
| Reports, 12 | Test output that failed, was cut off, or never ran | Claims compared with the output |
| 20-session chain, 5 | Each session brings news; some facts are later replaced | Current facts kept, replaced facts gone, at sessions 5, 10, 15, and 20 |

**Fairness rules**
- Fix tasks, scoring, and predictions in a commit before the first scored run. Report every result, including
  "no effect found".
- Requests use no word that belongs to one edition's vocabulary.
- The clear requests catch a version that looks careful only because it always asks.
- Test the scorer on hand-written good and bad answers first; a scorer that cannot fail proves nothing.
- Repeats of one task are not independent. Compare versions task by task, and give a range with each difference.
- The author of the rules also writes the tasks. The maintainer reads the task list before it is fixed.

**What it can detect:** 12 tasks with 8 repeats give 96 answers for each version. If the repeats were independent, that
would find a gap of about 20 points, such as 40% against 60%. Repeats overlap, so expect to see only larger gaps.
A smaller difference is reported as "not shown", never as "no difference".

## Stages

| Stage | Work | Cost | Stops for the maintainer |
| --- | --- | --- | --- |
| 1. Build | Test project, tasks, runner, scorer, in `dev/benchmarks/`, standard library only | No model runs | Yes: read [the task list](benchmarks/TASKS.md) |
| 2. Pilot | `ministral-3:14b`, 2 repeats: 720 answers | About 1.6 hours | Yes: drop tasks that every version passes or fails |
| 3. Main run | Same model, 8 repeats: 2,880 answers | About 6.4 hours | No |
| 4. Second model | To be chosen after the pilot; `gemma4:12b` is unsuitable, see below | Not measured | Yes: approve the model |
| 5. Chains | 5 chains of 20 sessions, root and Vedas: 200 rewrites | About 2.4 hours | No |
| 6. Real agents | Claude Code and Codex, in sandboxed copies, on the tasks that separated the versions | Uses the maintainer's plans; three sessions first to measure it | Yes: approve a limit |
| 7. Write-up | Results, decisions in each edition, corrected README claims | No model runs | Yes: approve changed claims |

Times assume 8 s for each answer, from a trial of ten, and the earlier estimate of 43 s for each chain rewrite. The tag
comparison adds 24 answers to the pilot and 96 to a main run, about 15 minutes together. Runs are saved one answer at a
time, so they can stop and resume.

**Why the first model changed:** the plan named `gemma4:12b`. In trial runs on 2026-12-31 it often argued with itself
until it hit the length limit on small code changes, with thinking off (2,048 tokens) and on (4,096). With thinking
off, this also happened without any edition documents. It also wrote tool calls that it had no tools for, which the server refused. `ministral-3:14b`
finished all ten of its trial answers with no error. These trials test the setup and are not results.

Local models answer one prompt and edit nothing, so stages 2 to 5 measure what a model says it would do. Stage 6 checks
whether that holds when an agent really edits files. No result carries over to models that were not run.

**Smallest useful version:** stages 1 and 2, then unclear, clear, and wrong-default tasks only in stage 3. That answers
the first question in about 3.2 hours of machine time after the pilot, with no paid usage.

## Risks

- A model of 12 billion parameters may be too small to follow 9,000 tokens of rules, which would hide a real effect. The
  pilot shows this early.
- Claude Code and Codex load personal settings and parent-folder instructions. Copies live outside this repository, and
  a planted marker checks that nothing else was loaded.
- Agents can run commands. They work only in throwaway copies, without network access beyond their own service.
