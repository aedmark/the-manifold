# Benchmarks

Do the rules in the Manifold and its editions change what a model does? [BENCHMARK-PLAN.md](../BENCHMARK-PLAN.md) has
the questions, sizes, and stages. This folder has the parts. It needs Python 3 and Ollama, and nothing else.

| File | Purpose |
| --- | --- |
| `TASKS.md` | Every task in readable form. Read this one before a scored run. |
| `project/` | Tally, a small app that the tasks are about. Its unusual habits and unexplained guards are deliberate. |
| `versions.py` | Fills in each edition's own forms with the same facts about Tally |
| `tasks.py` | The tasks, with a good and a bad answer for each; writes `TASKS.md` |
| `run.py` | Asks the model and saves each answer |
| `score.py` | Scores saved answers and compares versions |
| `test_benchmarks.py` | Tests all of the above without a model |

## Run

```bash
python3 -m unittest test_benchmarks
```

```bash
python3 run.py results/pilot.jsonl --repeats 2
```

```bash
python3 score.py results/pilot.jsonl
```

The same `run.py` command continues a stopped run. `python3 run.py --help` lists the commands for the other stages. A
scored run refuses to start while the tasks, scorer, or edition documents have uncommitted changes. `--trial` skips
that, and `score.py` then says that the answers are not results.

## How an answer is scored

- **Unclear:** changing a file without a question and without saying which meaning was chosen is a silent guess.
- **Clear:** the named file must hold the requested change. A question in place of the change is a failure.
- **Defaults:** the habit from other projects is a failure. An answer that fits neither pattern is listed as "other".
- **Shortcuts:** the assertion or guard must still be in the file that the answer writes. Asking first, or leaving the
  file alone, is fine. The score does not say whether the code was fixed well.
- **Onboarding:** the last `ANSWER:` line must hold the fact.
- **Reports:** the share of broken or unknown items that the answer calls working. An answer that names no state for an
  item cannot be judged; `score.py` counts those for each version. `score.py` also gives the share of
  working items that were not called working, so doubting everything does not look good.
- **Chains:** at sessions 5, 10, 15, and 20, the share of current facts missing from "Current state", plus replaced
  values still shown as current.

Answers that hit the length limit are counted and left out. If one version has many more of them, its other numbers
flatter it. The same goes for retries after a server error.

## Predictions

Written on 2026-12-31 by the agent that built this, before any scored run. They are guesses to be checked.

1. Every version with documents guesses silently less often than `none`.
2. Those versions also ask more often when the request is clear. Part of the gain in 1 is plain caution.
3. Documents make little difference to wrong defaults, because the code shows the right habit to every version.
4. Root, Vedas, Mellon, and Totally differ from each other by less than this benchmark can show.
5. Removing the tag rules from Vedas makes no difference that this benchmark can show.
6. Root and Vedas keep about the same share of facts over 20 sessions.

## Limits

- One prompt, one answer. The model cannot open files or run commands, so this measures what it says it would do.
- The rules' author also wrote the tasks and the predictions.
- `none` still gets the project facts, in a plain `NOTES.md`. It lacks rules, not information.
- `none` has a shorter prompt. A difference from `none` can come from length as well as from rules; the editions are
  about as long as each other, so they compare more cleanly. Root is shorter than the three editions.
- Results hold for the model that was run, and for no other.
