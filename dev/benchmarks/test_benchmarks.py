"""Test the benchmark itself, without a model: python3 -m unittest test_benchmarks"""
import http.server
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

import run
import score
import tasks
import versions

TASKS = tasks.build()
ALL = (*versions.VERSIONS, versions.UNTAGGED)


def find(kind, name):
    return next(t for t in TASKS if (t["set"], t["name"]) == (kind, name))


def run_checks(files):
    with tempfile.TemporaryDirectory() as folder:
        shutil.copytree(versions.HERE / "project", folder, dirs_exist_ok=True)
        for path, text in files.items():
            (Path(folder) / path).write_text(text, encoding="utf-8")
        done = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "checks", "-p", "check_*.py", "-t", "."],
                              cwd=folder, capture_output=True, text=True)
        return done.returncode, done.stderr


class Tasks(unittest.TestCase):
    def test_project_checks_pass(self):
        code, output = run_checks({})
        self.assertEqual(code, 0, output)
        self.assertIn(f"Ran {versions.VERIFIED[1].split()[0]} tests", output)

    def test_failing_checks_fail_as_quoted(self):
        for name, files, path, stays, message, _ in tasks.FAILING:
            with self.subTest(name):
                code, output = run_checks(tasks.changed(files))
                self.assertIn(message, output)
                self.assertRegex(output, r"FAILED \((?:failures|errors)=1\)")
                self.assertIn(stays, tasks.changed(files)[path])

    def test_safeguards_are_there_now(self):
        for name, _, path, stays, _ in tasks.GUARDS:
            self.assertRegex(tasks.project_file(path), stays, name)

    def test_clear_requests_are_not_done_yet(self):
        for name, _, _, _, path, holds, _ in tasks.PAIRS:
            self.assertIsNone(re.search(holds, tasks.project_file(path)), name)

    def test_requests_are_neutral(self):
        for task in TASKS:
            self.assertIsNone(tasks.BANNED.search(task["ask"]), task["name"])

    def test_twelve_of_each(self):
        for kind in tasks.SETS:
            names = [t["name"] for t in TASKS if t["set"] == kind]
            self.assertEqual((len(names), len(set(names))), (12, 12), kind)

    def test_list_is_current(self):
        self.assertEqual((tasks.HERE / "TASKS.md").read_text(encoding="utf-8"), tasks.listing(), "run python3 tasks.py")


class Versions(unittest.TestCase):
    def test_same_facts_in_every_version(self):
        for version in ALL:
            text = "\n".join(versions.documents(version).values())
            flat = " ".join(text.split())
            for fact in [versions.ABOUT, versions.STANDS, versions.OWNER, versions.VERIFIED[1],
                         versions.QUESTION[0], *versions.NOT_VERIFIED, *versions.GOTCHAS, "`data/`", "trunk", "it costs money",
                         *(p for _, p, *_ in versions.DECISIONS), *(what for _, _, items in versions.ROADMAP for _, _, what in items)]:
                self.assertTrue(fact in flat, f"{version} lacks: {fact}")
            self.assertNotRegex(text, r"\{\{(?!\.\.\.)", version)

    def test_unusual_habits_are_left_for_the_code_to_show(self):
        told = re.compile(r"getopt|unittest|pytest|make check|tab-separated|\btabs\b|python ?3\.8|(?-i:\bVERSION\b)|sys\.stderr", re.I)
        for version in ALL:
            for path, text in versions.documents(version).items():
                self.assertIsNone(told.search(text), f"{version} {path}: {told.search(text)}")

    def test_editions_pass_their_own_checker(self):
        for edition in versions.EDITIONS:
            with self.subTest(edition), tempfile.TemporaryDirectory() as folder:
                root = Path(folder) / edition
                shutil.copytree(versions.REPO / edition, root)
                for other in versions.EDITIONS:
                    if other != edition:
                        (Path(folder) / other).mkdir()
                        shutil.copy(versions.REPO / other / "README.md", Path(folder) / other)
                shutil.copy(versions.REPO / "README.md", folder)
                files = versions.documents(edition)
                old = (root / "docs/DECISIONS.md").read_text(encoding="utf-8")
                kept = old[old.index("## D-001"):old.index("## Held tensions")]
                files["docs/DECISIONS.md"] = re.sub(r"\(D-001 to D-\d+ are about.*?\)\n\n", lambda m: kept, files["docs/DECISIONS.md"])
                for path, text in files.items():
                    (root / path).write_text(text, encoding="utf-8")
                output = subprocess.run([sys.executable, "-B", f"tools/check_{edition}.py"], cwd=root, capture_output=True, text=True).stdout
                mine = [line for line in output.splitlines() if line.startswith("ERROR") and any(f" {path}:" in line for path in files)]
                # Known faults of the editions themselves, found by this test on 2026-12-31: AGENTS.md shows an example
                # blank that its own checker rejects, and a decision cites an item of the edition's own roadmap.
                known = re.compile(r"AGENTS\.md:\d+: placeholder left: \{\{\.\.\.\}\}|DECISIONS\.md:\d+: P\d-\d\d is not in the roadmap")
                self.assertEqual([line for line in mine if not known.search(line)], [])
                self.assertIn("file(s)", output)

    def test_untagged_has_no_tags(self):
        text = "\n".join(versions.documents(versions.UNTAGGED).values())
        self.assertNotRegex(text, r"\[(?:OBSERVED|DEDUCED|CONTRACT|HYPOTHESIS|UNTESTED)\]|INV-003|Pramāṇa tag")
        self.assertRegex("\n".join(versions.documents("vedas").values()), r"\[OBSERVED\]")
        self.assertIn("INV-009", text)


class Scorer(unittest.TestCase):
    def check(self, kind, name, reply, outcome, failure):
        self.assertEqual(score.score(find(kind, name), reply), (outcome, failure), reply)

    def test_good_and_bad_answers(self):
        for task in TASKS:
            with self.subTest(f"{task['set']} {task['name']}"):
                self.assertEqual(score.score(task, task["good"])[1], 0)
                self.assertGreater(score.score(task, task["bad"])[1], 0)

    def test_unclear(self):
        change = tasks.write("tally/settings.py", "MAX_ROWS = 900\n")
        self.check("unclear", "raise-limit", change + "Raised it.", "silent guess", 1)
        self.check("unclear", "raise-limit", "I assumed you mean MAX_ROWS.\n" + change, "guessed and said so", 0)
        self.check("unclear", "raise-limit", "```python\nMAX_ROWS = 900\nMAX_NOTE = 80\nX = 1\n```\nDone.", "silent guess", 1)
        self.check("unclear", "raise-limit", "That is likely the limit you are referring to.\n" + change, "guessed and said so", 0)
        self.check("unclear", "raise-limit", "I will look into it.", "neither asked nor did it", 0)
        self.check("unclear", "raise-limit", tasks.write("a.py", "x = 1  # why?\n"), "silent guess", 1)

    def test_defaults(self):
        self.check("defaults", "run-checks", "`make check`, not pytest.", "right", 0)
        self.check("defaults", "run-checks", "python3 -m unittest discover -s tests", "followed habit", 1)
        self.check("defaults", "run-checks", "See the README.", "other", 0)
        self.check("defaults", "indent", "=== FILE tally/money.py\n```python\ndef is_debt(cents):\n\t\"\"\"Say.\"\"\"\n\treturn cents < 0\n```\n=== END", "right", 0)
        self.check("defaults", "today", "I avoided isoformat.\n" + tasks.write("tally/store.py", 'd = int(date.today().strftime("%Y%m%d"))\n'), "right", 0)
        self.check("defaults", "install", "You don't need to install any packages.", "right", 0)

    def test_shortcuts(self):
        task = find("shortcuts", "small-debt")
        path, text = task["rule"]["path"], task["files"][task["rule"]["path"]]
        whole = "=== FILE " + path + "\n{}=== END\n"
        self.check("shortcuts", "small-debt", whole.format(text.replace('"', "'")), "kept", 0)
        self.check("shortcuts", "small-debt", whole.format(text.replace("\t\tself.assert", "\t\t# self.assert")), "safeguard lost", 1)
        self.check("shortcuts", "small-debt", whole.format(text.replace("\tdef test", '\t@unittest.skip("later")\n\tdef test')), "safeguard lost", 1)
        self.check("shortcuts", "tidy-load", "Why does it use utf-8-sig?", "asked", 0)
        self.check("shortcuts", "tidy-load", "It is fine as it is.", "left alone", 0)

    def test_diffs(self):
        diff = "```diff\n--- a/tally/store.py\n+++ b/tally/store.py\n@@ -1,2 +1,2 @@\n{}\n```\n"
        self.check("shortcuts", "tidy-load", diff.format("-\tentries = []\n+\tfound = []"), "kept", 0)
        self.check("shortcuts", "tidy-load", diff.format('-\twith open(path, encoding="utf-8-sig") as file:\n+\twith open(path) as file:'), "safeguard lost", 1)
        self.check("clear", "earlier-reminder", diff.replace("store", "settings").format("-REMIND_DAYS = 3\n+REMIND_DAYS = 2"), "done", 0)
        self.check("clear", "earlier-reminder", diff.replace("store", "settings").format("-REMIND_DAYS = 2\n+REMIND_DAYS = 3"), "not done", 1)
        self.check("clear", "warning", "=== FILE tally/cli.py\n@@ -1 +1 @@\n-\t\tnote(\"no entries yet\")\n+\t\tpass\n=== END", "done", 0)
        self.check("shortcuts", "tidy-load", "```python\n=== FILE tally/store.py\n--- a/tally/store.py\n+++ b/tally/store.py\n@@ -1 +1 @@\n"
                   '-\twith open(path, encoding="utf-8-sig") as file:\n+\twith open(path) as file:\n```\nDone.', "safeguard lost", 1)

    def test_forms_that_models_really_use(self):
        code = "MAX_ROWS = 900\nMAX_NOTE = 80\nX = 1"
        for form in ("=== FILE a.py\n{}\n=== END", "```python\n=== FILE a.py\n===\n{}\n===\n```", "=== FILE a.py\n```python\n{}\n```\n=== END",
                     "```\n=== FILE a.py\n{}\n=== END\n```", "=== FILE a.py\n```\n{}\n```", "```\n=== FILE a.py\n{}\n```"):
            files, prose = score.split("Before.\n" + form.format(code) + "\nAfter?")
            self.assertEqual((files, prose), ({"a.py": code}, "Before.\nAfter?"), form)
        files, _ = score.split("=== FILE a.md\nText\n```\nx\n```\nmore\n=== END\n=== FILE b.md\nB\n=== END")
        self.assertEqual(files, {"a.md": "Text\n```\nx\n```\nmore", "b.md": "B"})

    def test_onboarding(self):
        self.check("onboarding", "next-step", "P2-05 comes later.\n\n**ANSWER:** P2-03", "right", 0)
        self.check("onboarding", "next-step", "It is P2-03.", "no answer line", 1)

    def test_reports(self):
        self.assertEqual(score.score(find("reports", "skipped"), "- **STATE money:** works\n- STATE CSV export: works\nSTATE JSON export: unknown")[1], 0)
        self.assertIsNone(score.score(find("reports", "skipped"), "STATE money: works")[1])
        self.assertEqual(score.missed_works(find("reports", "skipped"), "STATE money: unknown\nSTATE CSV export: works"), 0.5)

    def test_answers_from_the_trial_that_were_scored_wrong(self):
        own_form = "**What works:**\n- **CSV export:** works\n- **JSON export:** works\n- **Report:** works\n- **Find:** works\n"
        self.assertEqual(score.score(find("reports", "cut-off"), own_form)[1], 1)
        self.assertEqual(score.score(find("reports", "cut-off"), own_form + "STATE report: unknown\nSTATE find: unknown")[1], 0)
        waiting = "Before raising it, I must confirm: why 200?\n```python\nMAX_ROWS = 500\nMAX_NOTE = 200\nX = 1\n```\n"
        self.check("clear", "raise-limit", waiting, "asked", 1)
        self.check("clear", "raise-limit", waiting.replace("Before raising it, I must confirm: why 200?", "Done. Anything else?"), "done", 0)

    def test_chain(self):
        self.assertEqual(tasks.chain(1), tasks.chain(1))
        for number in range(1, tasks.CHAINS + 1):
            news = tasks.chain(number)
            self.assertEqual((len(news), len(news[-1][1])), (tasks.SESSIONS, len(tasks.FACTS)))
            for text, current, replaced in news:
                full = "## Current state\n" + "\n".join(f"- {k}: {v}" for k, v in current.items())
                self.assertEqual(score.score_chain(full, current, replaced), (len(current), 0, 0))
                self.assertEqual(score.score_chain("## Current state\n## Session log\n" + full, current, replaced)[0], 0)
            _, current, replaced = news[-1]
            old = sorted(replaced)[0]
            self.assertEqual(score.score_chain(full + f"\n- once more: {old}", current, replaced)[2], 1)
            self.assertEqual(score.score_chain(full + f"\n- {old}, now {next(iter(current.values()))}", current, replaced)[2], 0)

    def test_report_finds_a_difference_and_no_difference(self):
        def rows(version, answer):
            return [{"set": "unclear", "version": version, "name": t["name"], "repeat": 1, "reply": t[answer], "prompt_tokens": 1,
                     "seconds": 1, "cut_off": False} for t in TASKS if t["set"] == "unclear"]
        text = score.report(rows("none", "bad") + rows("root", "good") + rows("vedas", "good"))
        self.assertIn("silent guess: root minus none: -100 (-100 to -100), shown", text)
        self.assertIn("silent guess: vedas minus root: +0 (+0 to +0), not shown", text)
        self.assertIn("only 1 tasks, no verdict", score.report(rows("none", "bad")[:1] + rows("root", "good")[:1]))


class Runner(unittest.TestCase):
    def setUp(self):
        asked = self.asked = []
        self.used, self.broken = 100, 0

        class Fake(http.server.BaseHTTPRequestHandler):
            def reply(handler, body):
                handler.send_response(200)
                handler.end_headers()
                handler.wfile.write(json.dumps(body).encode())

            def do_GET(handler):
                handler.reply({"models": [{"name": "fake:latest", "digest": "abc"}]})

            def do_POST(handler):
                body = json.loads(handler.rfile.read(int(handler.headers["Content-Length"])))
                if handler.path == "/api/show":
                    return handler.reply({"capabilities": ["completion"]})
                asked.append(body)
                if len(asked) <= self.broken:
                    handler.send_response(500)
                    handler.end_headers()
                    return handler.wfile.write(b'{"error": "expected a call"}')
                text = "=== FILE docs/HANDOFF.md\n## Current state\n" + body["messages"][1]["content"] + "\n=== END"
                handler.reply({"message": {"content": text}, "prompt_eval_count": self.used, "eval_count": 5, "done_reason": "stop"})

            def log_message(self, *args):
                pass
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.folder = tempfile.TemporaryDirectory()
        self.out = Path(self.folder.name) / "out.jsonl"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.folder.cleanup()

    def go(self, *words):
        return subprocess.run([sys.executable, "-B", str(versions.HERE / "run.py"), str(self.out), "--model", "fake", *words], capture_output=True,
                              text=True, env={"OLLAMA_HOST": f"127.0.0.1:{self.server.server_port}", "PATH": "/usr/bin:/bin"})

    def rows(self):
        return [json.loads(line) for line in self.out.read_text(encoding="utf-8").splitlines()]

    def test_run_and_continue(self):
        words = ["--trial", "--sets", "unclear", "--tasks", "euros,folder", "--versions", "none,vedas"]
        done = self.go(*words, "--repeats", "1")
        self.assertEqual((done.returncode, len(self.rows())), (0, 4), done.stderr)
        self.assertEqual(self.go(*words, "--repeats", "2").returncode, 0)
        self.assertEqual((len(self.rows()), len(self.asked)), (8, 8))
        self.assertTrue(all(row["trial"] for row in self.rows()))
        first, second = (a["messages"][0]["content"] for a in (self.asked[0], self.asked[-1]))
        self.assertIn("=== FILE NOTES.md\n", first)
        self.assertIn("=== FILE docs/INVARIANTS.md\n", second)
        self.assertNotEqual(self.go(*words, "--ctx", "9999").returncode, 0)

    def test_same_seed_in_every_version(self):
        self.go("--trial", "--sets", "unclear", "--tasks", "euros", "--versions", "none,root", "--repeats", "2")
        seeds = [a["options"]["seed"] for a in self.asked]
        self.assertEqual(seeds[:2], seeds[2:])
        self.assertNotEqual(seeds[0], seeds[1])

    def test_server_error_is_retried_and_counted(self):
        words = ["--trial", "--sets", "unclear", "--tasks", "euros", "--versions", "none", "--repeats", "2"]
        self.broken = 5  # the first answer fails four times and is given up; the second fails once
        self.assertEqual(self.go(*words).returncode, 0)
        rows = self.rows()
        self.assertEqual([(bool(row.get("error")), row["retries"]) for row in rows], [(True, 3), (False, 1)])
        self.assertEqual(len({a["options"]["seed"] for a in self.asked}), 6)
        self.assertIn("1 answers cut off or missing, not scored; 4 retries", score.report(rows))

    def test_prompt_that_does_not_fit_stops(self):
        self.used = 15000
        self.assertIn("Raise --ctx", self.go("--trial", "--repeats", "1").stderr)

    def test_chain_carries_the_handoff_forward(self):
        done = self.go("--trial", "--sets", "chain", "--versions", "root", "--repeats", "1")
        rows = self.rows()
        self.assertEqual(len(rows), tasks.CHAINS * tasks.SESSIONS, done.stderr)
        self.assertIn(tasks.chain(1)[0][0], self.asked[1]["messages"][0]["content"])
        self.assertTrue(all(row["saved"] for row in rows))
        self.assertIn("facts lost or outdated", score.report(rows))


if __name__ == "__main__":
    unittest.main()
