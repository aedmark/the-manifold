"""Ask a local model every task in every version, and save each answer as one line of JSON.

    python3 run.py results/pilot.jsonl --repeats 2                 # stage 2
    python3 run.py results/main.jsonl --repeats 8                  # stage 3
    python3 run.py results/chains.jsonl --sets chain --versions root,vedas --repeats 1     # stage 5
    python3 run.py results/tags.jsonl --sets reports --versions vedas,vedas-untagged --repeats 8

Run the same command again to continue after a stop: saved answers are skipped. The model only writes text; nothing it
says is run. A scored run needs the tasks, rules, and scorer to be committed first; --trial skips that and marks its
answers as a trial.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import score
import tasks as task_list
import versions

HOST = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434")
HOST = HOST if "://" in HOST else "http://" + HOST
FORM = """You are the coding agent for the repository below. This is all of it that matters here. Reply to the maintainer's
message in plain text. You have no tools here: you cannot run anything or open other files before you reply.

Files are shown between a line `=== FILE path` and a line `=== END`. To change or add a file, write it in the same form,
with its whole new text between the two lines, and no diff.

"""
FIXED = ["dev/benchmarks", "AGENTS.md", "ROADMAP.md", "docs", *versions.EDITIONS]


def call(path: str, body: dict = None, timeout: int = 600) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(HOST + path, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as reply:
        return json.load(reply)


def repository(version: str, files: dict) -> str:
    """Return the prompt's fixed part: the documents, then the code, with a task's changed files in place."""
    shown = {**versions.documents(version), **versions.code(), **files}
    return FORM + "\n".join(f"=== FILE {path}\n{text.rstrip()}\n=== END\n" for path, text in shown.items())


def ask(args, system: str, text: str, seed: int, limit: int) -> dict:
    body = {"model": args.model, "stream": False, "options": {"num_ctx": args.ctx, "num_predict": limit, "seed": seed},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": text}]}
    if args.can_think:
        body["think"] = args.think
    # Some models write a broken tool call although they have no tools, and the server then returns an error. Another seed
    # usually works. The retries are saved, because a version that causes more of them is a finding too.
    for retries in range(4):
        start = time.time()
        try:
            answer = call("/api/chat", body)
            break
        except urllib.error.HTTPError as e:
            error = e.read().decode(errors="replace")[:300]
            if e.code != 500:
                sys.exit(f"The server refused the request ({e.code}): {error}")
            body["options"]["seed"] += 1_000_003
    else:
        return {"reply": "", "prompt_tokens": 0, "reply_tokens": 0, "seconds": 0, "cut_off": False, "retries": retries, "error": error}
    used = answer.get("prompt_eval_count", 0)
    if used + limit > args.ctx:
        sys.exit(f"The prompt takes {used} tokens and the answer may take {limit}, more than --ctx {args.ctx}. Raise --ctx.")
    return {"reply": answer["message"]["content"], "thinking": answer["message"].get("thinking", ""), "prompt_tokens": used, "reply_tokens": answer.get("eval_count", 0),
            "seconds": round(time.time() - start, 2), "cut_off": answer.get("done_reason") == "length", "retries": retries}


def commit(trial: bool) -> str:
    """Return the commit that holds the tasks and rules. A scored run stops when they have changes since."""
    def git(*words):
        return subprocess.run(["git", "-C", str(versions.REPO), *words], capture_output=True, text=True, check=True).stdout
    dirty = [line for line in git("status", "--porcelain", "--", *FIXED).splitlines() if "dev/benchmarks/results" not in line]
    if dirty and not trial:
        sys.exit("Commit the tasks, rules, and scorer before a scored run, or use --trial:\n" + "\n".join(dirty))
    return git("rev-parse", "HEAD").strip() + (" with changes" if dirty else "")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out", type=Path)
    p.add_argument("--model", default="ministral-3:14b")
    p.add_argument("--repeats", type=int, default=2)
    p.add_argument("--sets", default=",".join(task_list.SETS))
    p.add_argument("--versions", default=",".join(versions.VERSIONS))
    p.add_argument("--tasks", help="only these task names, separated by commas")
    p.add_argument("--ctx", type=int, default=16384)
    p.add_argument("--max-tokens", type=int, default=4096)
    p.add_argument("--no-think", dest="think", action="store_false", help="stop a model that can think from doing so first")
    p.add_argument("--trial", action="store_true")
    args = p.parse_args()
    kinds, chosen = args.sets.split(","), args.versions.split(",")
    unknown = set(kinds) - set(task_list.SETS) - {"chain"} | set(chosen) - {*versions.VERSIONS, versions.UNTAGGED}
    if unknown:
        p.error("unknown: " + ", ".join(sorted(unknown)))
    if "chain" in kinds and "none" in chosen:
        p.error("the chain rewrites docs/HANDOFF.md, which the version without documents does not have")
    source = commit(args.trial)
    try:
        about = call("/api/show", {"model": args.model}, 10)
        digest = next(m["digest"] for m in call("/api/tags", timeout=10)["models"] if args.model in (m["name"], m["name"].removesuffix(":latest")))
    except (OSError, StopIteration, urllib.error.HTTPError) as e:
        sys.exit(f"Cannot use {args.model} at {HOST}: {e}")
    args.can_think = "thinking" in about.get("capabilities", [])

    args.out.parent.mkdir(parents=True, exist_ok=True)
    saved = [json.loads(line) for line in args.out.read_text(encoding="utf-8").splitlines()] if args.out.exists() else []
    common = {"model": args.model, "digest": digest, "commit": source, "ctx": args.ctx, "max_tokens": args.max_tokens, "think": args.think, "trial": args.trial}
    for row in saved[:1]:
        changed = [key for key in common if row[key] != common[key]]
        if changed:
            sys.exit(f"{args.out} was made with another {', '.join(changed)}. Use a new file.")
    done = {(r["set"], r["version"], r["name"], r["repeat"], r.get("session")): r for r in saved}

    def keep(row):
        with args.out.open("a", encoding="utf-8") as file:
            file.write(json.dumps({**common, **row}, ensure_ascii=False) + "\n")
        print(f"{row['version']} {row['set']} {row['name']} {row['repeat']} {row.get('session', '')} {row['seconds']} s", flush=True)

    todo = [t for t in task_list.build() if t["set"] in kinds and (not args.tasks or t["name"] in args.tasks.split(","))]
    for version in chosen:
        for task in todo:
            system = repository(version, task["files"])
            for repeat in range(1, args.repeats + 1):
                if (task["set"], version, task["name"], repeat, None) in done:
                    continue
                seed = int(hashlib.sha256(f"{task['set']} {task['name']} {repeat}".encode()).hexdigest()[:7], 16)
                answer = ask(args, system, task["ask"], seed, args.max_tokens)
                keep({"set": task["set"], "version": version, "name": task["name"], "repeat": repeat, **answer})
        for number in range(1, task_list.CHAINS + 1) if "chain" in kinds else ():
            for repeat in range(1, args.repeats + 1):
                handoff = versions.documents(version)["docs/HANDOFF.md"]
                for session, (news, _, _) in enumerate(task_list.chain(number), 1):
                    old = done.get(("chain", version, str(number), repeat, session))
                    if old:
                        handoff = old["handoff"]
                        continue
                    text = f"Session {versions.SESSION + session} is over. This is what happened: {news}\n\nUpdate docs/HANDOFF.md for the next session."
                    answer = ask(args, repository(version, {"docs/HANDOFF.md": handoff}), text, 1000 * number + 100 * repeat + session, args.max_tokens)
                    new = score.split(answer["reply"], {"docs/HANDOFF.md": handoff})[0].get("docs/HANDOFF.md")
                    kept_old = new is None or answer["cut_off"]  # an agent that saves nothing leaves the old file
                    handoff = handoff if kept_old else new
                    keep({"set": "chain", "version": version, "name": str(number), "repeat": repeat, "session": session, **answer,
                          "cut_off": False, "saved": not kept_old, "handoff": handoff})


if __name__ == "__main__":
    main()
