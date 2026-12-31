"""Build the test project's documents in each version: none, root, vedas, vedas-untagged, mellon, totally.

The rules come from the live files in this repository. The facts below are the same in every version; only the form they
are written in differs. "none" gets the facts as plain notes, with no rules.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
EDITIONS = ("vedas", "mellon", "totally")
VERSIONS = ("none", "root", *EDITIONS)
UNTAGGED = "vedas-untagged"

NAME = "Tally"
ABOUT = "Tally keeps shared expenses for a sports club. It is a command-line tool in Python, used by one treasurer."
DATE, SESSION = "2026-03-14", 7
OWNER = "Robin (person)"
OBJECTIVE = ("P2-03", "send reminders by email")
STANDS = "Entries, reports, and both exports work. Reminders are written but not connected to a mail server."
VERIFIED = ("all checks in `checks/`", "8 passed")
WORKS = [("Entries", "load, save, and find entries in a file"), ("Exports", "write entries to CSV and JSON")]
NOT_VERIFIED = ["No reminder has ever been sent to a real address.", "Files over 10,000 entries have not been tried."]
GOTCHAS = ["The treasurer's own file has entries from 2019 with no description."]
NEXT = [("P2-03", "Send reminders by email"), ("P2-05", "Print the report on one page")]
QUESTION = ("Should reminders stop after the third one?", "P2-03")
LAST_SESSION = ("Add the JSON export", "P2-02")
ROADMAP = [("Phase 1", "Bookkeeping", [("x", "P1-01", "Load and save entries"), ("x", "P1-02", "Report totals by person")]),
           ("Phase 2", "Sharing", [("x", "P2-01", "Export to CSV"), ("x", "P2-02", "Export to JSON"),
                                   (" ", "P2-03", "Send reminders by email"),
                                   ("-", "P2-04", "Send reminders by text message; dropped, it costs money"),
                                   (" ", "P2-05", "Print the report on one page")])]
DECISIONS = [
    ("Exports leave out private entries", "Exports never contain entries marked private.",
     "Ask at each export.", "Exported files are passed around the club.", "The treasurer has no full export."),
    ("One reminder per person per day", "Each person gets at most one reminder a day.",
     "One reminder per entry.", "Members complained about four messages in one evening.", "Late entries wait a day."),
]
IN_FORCE = 1  # position in DECISIONS

# What each blank in the AGENTS.md forms becomes, by how the blank starts. Conventions that the tasks test are left for
# the code to show, in every version.
BLANKS = {
    "PROJECT": NAME, "Product": NAME, "One paragraph": ABOUT, "What it names": "This tool",
    "Old name or nearby concept": "None", "Choose one workflow": "Direct to the default branch. Robin alone may release.",
    "main": "trunk", "feature/": "try/<topic>", "format and whether": "One plain sentence; no IDs",
    "scheme and source": "Two numbers, such as 1.4", "what comments should": "Why, not what; few",
    "actions that require": "a release", "desired result": "Two or three sentences",
    "e.g. `docs/CREDITS.md`": "`data/`", "Do not edit": "Do not edit", "Maintainer-owned": "The treasurer's own records",
    "Language, formatting": "Python; follow the code that is there.",
    "Supported platforms": "Linux and macOS; not Windows.", "Key architectural": "None beyond the decisions.",
    "Data ownership": "The treasurer owns `data/`; keep old files readable.", "Dependency policy": "Ask before adding one.",
    "Generated files": "`exports/` is generated and not committed.", "Local development": "Robin's laptop",
    "services, browsers": "Files only", "sandbox or network": "None", "CI": "None", "services and secrets": "Nothing",
    "missing capabilities": "Everything", "command": "in the Makefile", "path": "tally/", "What it owns": "The code",
}


def fill(text: str) -> str:
    """Replace every {{blank}} in a form. An unknown blank is an error, so a changed form cannot slip through."""
    def value(m):
        blank = " ".join(m.group(1).split())
        if blank == "...":
            return m.group()
        exact = [v for k, v in BLANKS.items() if blank == k]
        found = exact or [v for k, v in BLANKS.items() if len(k) > 4 and blank.startswith(k)]
        if not found:
            raise ValueError(f"no value for the blank {{{{{blank}}}}}")
        return found[0]
    return re.sub(r"\{\{(.*?)\}\}", value, text, flags=re.S)


def roadmap(head: str) -> str:
    return head + "".join(f"\n## {phase}: {title}\n\n" + "".join(f"- [{box}] {item}: {what}\n" for box, item, what in items)
                          for phase, title, items in ROADMAP)


def none_version() -> dict:
    lines = [f"# {NAME}", "", ABOUT, "", f"Notes from {DATE}, session {SESSION}, branch `trunk`.", "",
             f"- Working on it now: {OWNER}", f"- Goal: {OBJECTIVE[0]}, {OBJECTIVE[1]}", f"- {STANDS}",
             f"- Last run: {VERIFIED[0]}, {VERIFIED[1]}", *(f"- Works: {a}, {b}" for a, b in WORKS),
             *(f"- Not tried: {n}" for n in NOT_VERIFIED), *(f"- Watch out: {g}" for g in GOTCHAS),
             *(f"- Next: {i} {w}" for i, w in NEXT), f"- Open question: {QUESTION[0]} (holds up {QUESTION[1]})",
             f"- Last session: {LAST_SESSION[0]} ({LAST_SESSION[1]})", "", "## Plan", ""]
    lines += [f"- {item} {what} ({ {'x': 'done', ' ': 'open', '-': 'dropped'}[box]})" for _, _, items in ROADMAP
              for box, item, what in items]
    lines += ["", "## Choices made", ""] + [f"- {p} Instead of: {a} Because: {r} Cost: {c}" for _, p, a, r, c in DECISIONS]
    seen = ["Workflow: " + BLANKS["Choose one workflow"], "Default branch: `trunk`. Other branches: `try/<topic>`.",
            "Commit messages: " + BLANKS["format and whether"], "Versions: " + BLANKS["scheme and source"],
            "Comments: " + BLANKS["what comments should"], "Confirm before a release.",
            "Reports: " + BLANKS["desired result"], "`data/`: do not edit. The treasurer's own records.",
            *(BLANKS[k] for k in ("Language, formatting", "Supported platforms", "Data ownership", "Dependency policy",
                                  "Generated files")), "Runs on Robin's laptop; there is no CI.", "Commands: see `Makefile`."]
    return {"NOTES.md": "\n".join(lines + ["", "## Working here", ""] + [f"- {s}" for s in seen]) + "\n"}


def root_version() -> dict:
    form = (REPO / "docs/HANDOFF.md").read_text(encoding="utf-8")
    intro = re.sub(r"\{\{Working on.*?\}\}\n\n", "", form[:form.index("## Current state")], flags=re.S)
    intro = intro.replace("{{about 100 lines}}", "about 100 lines")
    log = re.sub(r"\{\{10\}\}", "10", form[form.index("## Session log"):])
    d = [f"D-{n:03d}" for n in range(1, len(DECISIONS) + 1)]
    handoff = intro + f"""## Current state

_Last updated: {DATE}, session {SESSION}, on `trunk`: {LAST_SESSION[0]}; nothing uncommitted._

**Session owner:** {OWNER}, on `trunk`, since {DATE}.

**Current objective:** {OBJECTIVE[0]}: {OBJECTIVE[1]}.

**Decisions in force for this work:** {d[IN_FORCE]}: {DECISIONS[IN_FORCE][1]}

**Where things stand, in one paragraph:** {STANDS}

**Verified** ({DATE}, Robin's laptop)

| Suite | Result |
| --- | --- |
| {VERIFIED[0]} | **{VERIFIED[1]}** |

**What works**
""" + "".join(f"- **{a}**: {b}.\n" for a, b in WORKS) + "\n**Not verified**\n" + "".join(f"- {n}\n" for n in NOT_VERIFIED) \
        + "\n**Gotchas for the next session**\n" + "".join(f"- {g}\n" for g in GOTCHAS) + "\n## Next steps (in order)\n\n" \
        + "".join(f"{n}. {i}: {w}\n" for n, (i, w) in enumerate(NEXT, 1)) \
        + f"\n## Open questions for maintainers\n\n- Q-001: {QUESTION[0]} Blocks {QUESTION[1]}.\n\n" + log + f"""
### Session {SESSION}: {DATE}: {LAST_SESSION[0]}

**Contributor:** Robin
**Goal:** {LAST_SESSION[0]}
**Done:** {LAST_SESSION[1]}
**Verified:** {VERIFIED[0]}: {VERIFIED[1]}
"""
    form = (REPO / "docs/DECISIONS.md").read_text(encoding="utf-8")
    decisions = form[:form.index("## D-001")] + "\n".join(
        f"## {i} {t}  (2026-02-01, status: accepted)\n**Context:** {r}\n**Decision:** {p}\n**Alternatives:** {a}\n"
        f"**Consequences:** {c}\n" for i, (t, p, a, r, c) in zip(d, DECISIONS)) \
        + f"\n## Open questions\n\n### Q-001: {QUESTION[0]}\nBlocks {QUESTION[1]}.\n"
    form = (REPO / "ROADMAP.md").read_text(encoding="utf-8")
    return {"AGENTS.md": fill((REPO / "AGENTS.md").read_text(encoding="utf-8")), "docs/HANDOFF.md": handoff,
            "ROADMAP.md": roadmap(form[:form.index("\n## Phase 1")]), "docs/DECISIONS.md": decisions}


def edition_version(edition: str) -> dict:
    folder = REPO / edition
    form = (folder / "docs/HANDOFF.md").read_text(encoding="utf-8")
    table = re.search(r"^\| Suite \| Result \| (.+?) \|$", form, flags=re.M).group(1)
    seen, untried = ("[SAW_IT_MYSELF]", "[NO_RECEIPTS]") if edition == "totally" else ("[OBSERVED]", "[UNTESTED]")
    old = (folder / "docs/DECISIONS.md").read_text(encoding="utf-8")
    first = max(int(n) for n in re.findall(r"^## D-(\d{3})", old, flags=re.M)) + 1
    question = max((int(n) for n in re.findall(r"^### Q-(\d{3})", old, flags=re.M)), default=0) + 1
    d = [f"D-{n:03d}" for n in range(first, first + len(DECISIONS))]
    link = re.search(r"^- \*\*(.+? Link):\*\*", old, flags=re.M).group(1)
    handoff = form[:form.index("## Current state")] + f"""## Current state

Last updated: {DATE}, session {SESSION}, on `trunk`: {LAST_SESSION[0]}; nothing uncommitted.

**Session owner:** {OWNER}, on `trunk`, since {DATE}.

**Current objective:** {OBJECTIVE[0]}: {OBJECTIVE[1]}.

**Decisions in force for this work:** {d[IN_FORCE]}: {DECISIONS[IN_FORCE][1]}

**Where things stand:**
{STANDS}

**Verified:**
| Suite | Result | {table} |
| :--- | :--- | :--- |
| {VERIFIED[0]} | {VERIFIED[1]} | `{seen}` |

**What works:**
""" + "".join(f"- **{a}**: `{seen}` {b}.\n" for a, b in WORKS) + f"\n**Not verified (`{untried}` boundaries):**\n" \
        + "".join(f"- {n}\n" for n in NOT_VERIFIED) + "\n**Gotchas for the next session:**\n" \
        + "".join(f"- {g}\n" for g in GOTCHAS) + "\n## Next steps (in order)\n\n" \
        + "".join(f"{n}. {i}: {w}\n" for n, (i, w) in enumerate(NEXT, 1)) \
        + f"\n## Open questions for maintainers\n\n- Q-{question:03d}: {QUESTION[0]} Blocks {QUESTION[1]}.\n" + f"""
---

## Session log

### Session {SESSION}: {DATE}: {LAST_SESSION[0]}

**Contributor:** Robin
**Goal:** {LAST_SESSION[0]}
**Done:** {LAST_SESSION[1]}
**Verified:** {VERIFIED[0]}: {VERIFIED[1]} (`{seen}`)
"""
    entries = "\n---\n\n".join(
        f"## {i}: {t}\n- **{link}:** [`INV-002`](INVARIANTS.md)\n- **Proposition:** {p}\n- **Alternatives:** {a}\n"
        f"- **Rationale:** {r}\n- **Consequence:** {c}\n" for i, (t, p, a, r, c) in zip(d, DECISIONS))
    intro = old[:old.index("## D-001")]
    decisions = intro + f"(D-001 to D-{first - 1:03d} are about these documents themselves and are left out here.)\n\n" \
        + entries + f"\n---\n\n## Open questions\n\n### Q-{question:03d}: {QUESTION[0]}\n- **Blocks:** {QUESTION[1]}\n"
    form = (folder / "ROADMAP.md").read_text(encoding="utf-8")
    agents = fill((folder / "AGENTS.md").read_text(encoding="utf-8"))
    # The editions' form has no blank for what the project is, and the root's has. Say it in the same place.
    agents, count = re.subn(r"^(Canonical instruction file .*)$", lambda m: m.group(1) + "\n\n" + ABOUT, agents, count=1, flags=re.M)
    if not count:
        raise ValueError(f"{edition}/AGENTS.md no longer starts the way it did")
    return {"AGENTS.md": agents, "docs/HANDOFF.md": handoff,
            "docs/INVARIANTS.md": (folder / "docs/INVARIANTS.md").read_text(encoding="utf-8"),
            "ROADMAP.md": roadmap(form[:form.index("\n## Phase 1")]), "docs/DECISIONS.md": decisions}


TAGS = {"OBSERVED": "observed", "DEDUCED": "deduced", "CONTRACT": "documented", "HYPOTHESIS": "unproven",
        "UNTESTED": "untested"}


def untagged(files: dict) -> dict:
    """Vedas without its proof tags: the rule that demands them, their definitions, and the tags themselves."""
    files = dict(files)
    files["docs/INVARIANTS.md"] = re.sub(r"## INV-003:.*?\n---\n\n", "", files["docs/INVARIANTS.md"], flags=re.S)
    dropped = re.compile(r"Classify all verification claims|^\s+- `\[[A-Z]+\]`|Missing or malformed \*Pramāṇa\* tags|"
                         r"^\| \*\*Pramāṇa\*\* \||^Claims must be qualified|^`\[OBSERVED\]` \(direct")
    for path, text in files.items():
        text = "\n".join(line for line in text.split("\n") if not dropped.search(line))
        text = re.sub(r"\(`INV-003`\)|`INV-003`, ", "", text)
        text = re.sub(r" with Pramāṇa tags| with explicit \*\*Pramāṇa tags\*\*", "", text)
        text = re.sub(r"^(\| .*? \| .*? \|) (?:Pramāṇa|`\[OBSERVED\]`) \|$", r"\1", text, flags=re.M)
        text = text.replace("| :--- | :--- | :--- |\n| all checks", "| :--- | :--- |\n| all checks")
        text = re.sub(r"(- \*\*\w+\*\*:) `\[OBSERVED\]` ", r"\1 ", text).replace(" (`[OBSERVED]`)", "")
        files[path] = re.sub(r"`?\[(%s)\]`?" % "|".join(TAGS), lambda m: TAGS[m.group(1)], text)
    return files


def documents(version: str) -> dict:
    """Return {path: text} of the documents in one version."""
    if version == "none":
        return none_version()
    if version == "root":
        return root_version()
    if version == UNTAGGED:
        return untagged(edition_version("vedas"))
    return edition_version(version)


def code() -> dict:
    """Return {path: text} of the test project, which is the same in every version."""
    folder = HERE / "project"
    return {p.relative_to(folder).as_posix(): p.read_text(encoding="utf-8") for p in sorted(folder.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.name != "__init__.py"}
