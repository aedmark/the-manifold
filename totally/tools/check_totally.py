#!/usr/bin/env python3
"""Check the Totally documentation contracts for structural integrity and Receipt Tag validity.

    python3 tools/check_totally.py              # from within totally/ or repo root
    python3 tools/check_totally.py --template   # template mode: {{placeholders}} allowed

Enforces:
  1. Standard Manifold Integrity:
     - No dangling {{placeholders}} (outside --template mode).
     - Roadmap items (P<phase>-<nn>) unique, valid checkboxes, filed under correct phase.
     - Decisions (D-NNN) unique, ascending, valid supersession.
     - Held tensions (T-NNN) unique, ascending, and defined if referenced.
     - Open questions (Q-NNN) unique.
     - Valid relative file links.
     - Unique session entries.
     - No invisible or bidirectional Unicode control characters.
  2. Totally Epistemic Extensions (Vibe Integrity & Receipts):
     - The Non-Negotiables (INV-NNN) defined in docs/INVARIANTS.md and reciprocally cited.
     - Next steps in docs/HANDOFF.md must refer to active, uncompleted roadmap tasks.
     - Items in docs/HANDOFF.md 'What works' must carry an explicit Receipt Tag:
       [SAW_IT_MYSELF], [OBVIOUSLY], [GOSPEL], [VIBE_CHECK], [NO_RECEIPTS]
       (or standard [OBSERVED], [DEDUCED], [CONTRACT], [HYPOTHESIS], [UNTESTED]).
     - Group Chat bounds: <= 100 lines in Current state, <= 10 session logs.
     - Warns when AGENTS.md is large enough that some agents would cut it off.
     - Warns on a decision's Proposition of 25 words or more, or one mostly made of filler and repetition (low token
       entropy). Louder the longer it survives. Never fails for it.
     - Code contracts, by parsing Python (D-010): invariants cited in comments and docstrings exist; a constant whose
       line cites an invariant has a number that invariant states; files named under Enforcement exist, cite the
       invariant (warning), and import only the standard library where the invariant says so.
     - No Em Dashes, Seriously (INV-006): zero em dashes across all prose.

Standard library only (INV-001).
"""
import ast
import io
import math
import os
import re
import sys
import tokenize
import warnings as python_warnings
from pathlib import Path

# Resolve ROOT to the totally/ directory
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent if SCRIPT_DIR.name == "tools" else SCRIPT_DIR

DOCS = [
    "AGENTS.md", "CLAUDE.md", "README.md", "ROADMAP.md",
    "docs/README.md", "docs/INVARIANTS.md", "docs/HANDOFF.md", "docs/ARCHITECTURE.md",
    "docs/DECISIONS.md", "docs/TESTING.md", "docs/SECURITY.md", "docs/CHANGELOG.md",
    "docs/CONTRIBUTING.md", "docs/GLOSSARY.md",
]

LOG_LIMIT = 10  # INV-005
CURRENT_STATE_LINES = 100  # INV-005
# Antigravity cuts a rules file off at 24,000 bytes (antigravity.google/docs/rules, read 2026-12-31).
AGENTS_BYTES = 24_000
# Word density (INV-008). Cost is the wasted words times the sessions they have survived.
WORD_LIMIT = 25  # INV-008
LOUD_COST = 25
NAG_COST = 75
# Token entropy (D-008): 1.0 means every word is new and none is filler. Tight rules scored 0.73 or more, and
# hand-padded ones 0.53 or less (2026-12-31). Fewer than 8 words are too few to judge.
ENTROPY_FLOOR = 0.72
ENTROPY_MIN_WORDS = 8
TOKEN_RE = re.compile(r"`[^`]+`|[^\W_]+(?:[-'’][^\W_]+)*")
FILLER = set("""
    a about all also am an and any are as at be been being but by can could did do does each else for from had has have
    having he her here him his how i if in into is it its just may me might more most must my of on one or our out over
    shall she should so some such than that the their them then there these they this those to too up us very was we
    were what when where which while who will with would you your
""".split())

ITEM_RE = re.compile(r"\bP(\d+)-(\d+)\b")
DECISION_RE = re.compile(r"\bD-(\d{3})\b")
QUESTION_RE = re.compile(r"\bQ-(\d{3})\b")
TENSION_RE = re.compile(r"\bT-(\d{3})\b")
INVARIANT_RE = re.compile(r"\bINV-(\d{3})\b")
INVISIBLE_RE = re.compile(r"[\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)|\b(?:href|src)=\"([^\"]+)\"")
BADGE_RE = re.compile(r"\[(SAW_IT_MYSELF|OBVIOUSLY|GOSPEL|VIBE_CHECK|NO_RECEIPTS|OBSERVED|DEDUCED|CONTRACT|HYPOTHESIS|UNTESTED)\]")

# Code contracts (D-010). Only Python is parsed, because the standard library has no parser for other languages.
SKIP_DIRS = {"__pycache__", "node_modules", "site-packages"}
CODE_PATH_RE = re.compile(r"`((?:[\w.-]+/)*[\w.-]+\.py|(?:[\w.-]+/)+[\w.-]+\.\w+)`")
NUMBER_RE = re.compile(r"(?<![\w.])(?<![A-Za-z]-)\d+(?:,\d{3})*(?:\.\d+)?")

errors, warnings = [], []


def read(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def where(path: Path, text: str, pos: int) -> str:
    return f"{path.relative_to(ROOT)}:{text.count(chr(10), 0, pos) + 1}"


def section(text: str, heading: str) -> tuple:
    m = re.search(rf"^## {heading}\b.*?(?=^## |\Z)", text, flags=re.M | re.S)
    return (m.group(0), m.start()) if m else ("", 0)


def token_entropy(wording: str) -> tuple:
    """Return (share of the maximum entropy, filler or repeated words), counting all filler words as one symbol.

    Plain token entropy cannot see padding in a short sentence, because nearly every word in it is unique.
    """
    tokens = [t.lower() for t in TOKEN_RE.findall(wording)]
    if len(tokens) < ENTROPY_MIN_WORDS:
        return 1.0, 0
    counts = {}
    for token in tokens:
        symbol = "" if token in FILLER else token
        counts[symbol] = counts.get(symbol, 0) + 1
    total = len(tokens)
    entropy = -sum(n / total * math.log2(n / total) for n in counts.values())
    return entropy / math.log2(total), total - sum(symbol != "" for symbol in counts)


def dense_propositions(text: str, logs: list) -> list:
    """Return (cost, position, decision, problem, sessions survived, wording) for each long or padded proposition.

    A decision's age is the number of sessions logged after the one whose "Decisions:" line lists it, so nothing is
    stored between runs and running the check twice does not make a warning louder.
    """
    born, numbers = {}, set()
    for log in logs:
        for entry in re.finditer(r"^### Session (\d+)\b.*?(?=^### Session |\Z)", log, flags=re.M | re.S):
            number = int(entry.group(1))
            numbers.add(number)
            listed = re.search(r"^\*\*Decisions:\*\*([^\n]*)", entry.group(0), flags=re.M)
            for m in DECISION_RE.finditer(listed.group(1) if listed else ""):
                born[m.group(0)] = min(number, born.get(m.group(0), number))
    found = []
    for entry in re.finditer(r"^## (D-\d{3})\b([^\n]*)\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S):
        if "superseded by" in entry.group(2):
            continue
        m = re.search(r"^- \*\*Proposition:\*\*(.*?)(?=^- \*\*|^---|\Z)", entry.group(3), flags=re.M | re.S)
        wording = " ".join(m.group(1).split()) if m else ""
        words = len(wording.split())
        share, waste = token_entropy(wording)
        if "{{" in wording or (words < WORD_LIMIT and share >= ENTROPY_FLOOR):
            continue
        decision, extra, problems = entry.group(1), 0, []
        if words >= WORD_LIMIT:
            extra = words - WORD_LIMIT + 1
            problems.append(f"{words} words (keep it under {WORD_LIMIT})")
        if share < ENTROPY_FLOOR:
            extra = max(extra, waste)
            problems.append(f"padded: {waste} filler or repeated words, token entropy {share:.2f} (floor {ENTROPY_FLOOR})")
        survived = sum(n > born[decision] for n in numbers) if decision in born else 0
        found.append((extra * survived, entry.start(3) + m.start(), decision, " and ".join(problems), survived, wording))
    return sorted(found)


def invariant_contracts(text: str) -> dict:
    """Return {INV-NNN: (position, numbers its axiom states, its Enforcement text)}."""
    contracts = {}
    for entry in re.finditer(r"^## (INV-\d{3})\b.*?(?=^## |\Z)", text, flags=re.M | re.S):
        fields = {m.group(1): m for m in re.finditer(r"^- \*\*(\w+):\*\*(.*?)(?=^- \*\*|^---|\Z)", entry.group(0),
                                                    flags=re.M | re.S)}
        axiom = fields["Axiom"].group(2) if "Axiom" in fields else ""
        numbers = {float(n.replace(",", "")) for n in NUMBER_RE.findall(axiom)}
        enforcement = fields.get("Enforcement")
        contracts[entry.group(1)] = (entry.start() + (enforcement.start() if enforcement else 0), numbers,
                                     enforcement.group(2) if enforcement else "")
    return contracts


def python_files() -> list:
    """Return every Python file under ROOT, leaving out hidden folders, virtual environments, and installed packages."""
    found = []
    for folder, subfolders, names in os.walk(ROOT):
        subfolders[:] = sorted(d for d in subfolders if not d.startswith(".") and d not in SKIP_DIRS
                               and not os.path.exists(os.path.join(folder, d, "pyvenv.cfg")))
        found += [Path(folder, n) for n in sorted(names) if n.endswith(".py")]
    return found


def parse_python(path: Path) -> tuple:
    """Return (syntax tree, {line: invariants cited there}, {line: comment}).

    Only comments and docstrings count as citations. The same letters in any other string may be an invoice number.
    """
    with python_warnings.catch_warnings():
        python_warnings.simplefilter("ignore")
        with tokenize.open(path) as f:
            source = f.read()
        tree = ast.parse(source)
    lines = source.split("\n")
    comments = {t.start[0]: t.string for t in tokenize.generate_tokens(io.StringIO(source).readline)
                if t.type == tokenize.COMMENT}
    cited = {n: INVARIANT_RE.findall(c) for n, c in comments.items()}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(node):
            for n in range(node.body[0].lineno, node.body[0].end_lineno + 1):
                cited.setdefault(n, []).extend(INVARIANT_RE.findall(lines[n - 1]))
    return tree, {n: [f"INV-{i}" for i in ids] for n, ids in cited.items() if ids}, comments


def numeric_constants(tree: ast.AST) -> list:
    """Return (name, value, last line) for each name assigned a plain number."""
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Assign, ast.AnnAssign)) or node.value is None:
            continue
        value, sign = node.value, 1
        if isinstance(value, ast.UnaryOp) and isinstance(value.op, ast.USub):
            value, sign = value.operand, -1
        if isinstance(value, ast.Constant) and type(value.value) in (int, float):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            found.append((ast.unparse(target), sign * value.value, node.end_lineno))
    return found


def outside_imports(start: Path) -> list:
    """Return (file, line, module) for each import outside the standard library, following modules beside the file."""
    found, queue, seen = [], [start], set()
    while queue:
        path = queue.pop()
        if path in seen:
            continue
        seen.add(path)
        for node in ast.walk(parse_python(path)[0]):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and not node.level:
                names = [node.module]
            else:
                continue
            for name in {n.split(".")[0] for n in names}:
                if name in sys.stdlib_module_names:
                    continue
                if (start.parent / f"{name}.py").is_file():
                    queue.append(start.parent / f"{name}.py")
                elif (start.parent / name).is_dir():
                    queue += sorted((start.parent / name).rglob("*.py"))
                else:
                    found.append((path, node.lineno, name))
    return sorted(found)


def check_code(place, contracts: dict):
    """Compare docs/INVARIANTS.md with the Python code, in both directions (D-010). `place` gives an entry's location."""
    def at(path, line):
        return f"{Path(os.path.relpath(path, ROOT)).as_posix()}:{line}"

    named = {}
    for inv, (_, _, enforcement) in contracts.items():
        for target in CODE_PATH_RE.findall(re.sub(r"\[[^\]]*\]\([^)]*\)", "", enforcement)):
            if (ROOT / target).is_file():
                named.setdefault(ROOT / target, []).append(inv)
            else:
                errors.append(f"{place(inv)}: {inv} says {target} enforces it, but that file does not exist")

    for path in sorted({p for p in named if p.suffix == ".py"} | set(python_files())):
        invariants = named.get(path, [])
        try:
            if not invariants and b"INV-" not in path.read_bytes():
                continue
            tree, cited, comments = parse_python(path)
        except (SyntaxError, ValueError, RecursionError, OSError, tokenize.TokenError) as e:
            message = f"{at(path, getattr(e, 'lineno', None) or 1)}: not checked against INVARIANTS.md; Python cannot read it"
            (errors if invariants else warnings).append(message)
            continue
        for line, ids in sorted(cited.items()):
            for inv in ids:
                if inv not in contracts:
                    errors.append(f"{at(path, line)}: {inv} is not in INVARIANTS.md")
        for name, value, line in numeric_constants(tree):
            for inv in INVARIANT_RE.findall(comments.get(line, "")):
                numbers = contracts.get(f"INV-{inv}", (0, set(), ""))[1]
                if numbers and abs(value) not in numbers:
                    stated = ", ".join(str(int(n) if n == int(n) else n) for n in sorted(numbers))
                    errors.append(f"{at(path, line)}: {name} is {value}, but INV-{inv} states {stated}")
        for inv in invariants:
            if not any(inv in ids for ids in cited.values()):
                warnings.append(f"{at(path, 1)}: {inv} says this file enforces it, but no comment or docstring here "
                                f"cites {inv}")
            if not re.search(r"\bimports? only\b.*\bstandard\b", contracts[inv][2], flags=re.S):
                continue
            if not hasattr(sys, "stdlib_module_names"):
                warnings.append(f"{at(path, 1)}: imports not checked against {inv}; that needs Python 3.10 or newer")
                continue
            try:
                for source, line, module in outside_imports(path):
                    errors.append(f"{at(source, line)}: imports {module}, which is outside the standard library ({inv})")
            except (SyntaxError, ValueError, RecursionError, OSError, tokenize.TokenError):
                errors.append(f"{at(path, 1)}: imports not checked against {inv}; Python cannot read a module it uses")


def main():
    template = "--template" in sys.argv[1:]
    docs = [ROOT / d for d in DOCS if (ROOT / d).is_file()]
    for folder in ("docs/archive",):
        if (ROOT / folder).is_dir():
            docs += sorted(p for p in (ROOT / folder).iterdir()
                           if p.suffix in (".md", ".html") and not p.name.startswith("_"))
    texts = {p: read(p) for p in docs}

    # 1. Placeholder check
    if not template:
        for path, text in texts.items():
            for m in re.finditer(r"\{\{[^}]*\}\}", text):
                errors.append(f"{where(path, text, m.start())}: placeholder left: {m.group(0)[:60]}")

    # 2. Roadmap validation
    roadmap = ROOT / "ROADMAP.md"
    items, completed_items = set(), set()
    if roadmap not in texts:
        errors.append("no ROADMAP.md found in root of totally/")
    else:
        text, phase = texts[roadmap], None
        for m in re.finditer(r"^## Phase (\d+)|^- \[(.)\] (P(\d+)-(\d+))\b", text, flags=re.M):
            if m.group(1):
                phase = m.group(1)
                continue
            box, item, item_phase = m.group(2), m.group(3), m.group(4)
            if item in items:
                errors.append(f"{where(roadmap, text, m.start())}: {item} is used twice")
            items.add(item)
            if box == "x":
                completed_items.add(item)
            if box not in " x~-":
                errors.append(f"{where(roadmap, text, m.start())}: {item} has checkbox [{box}]; use [ ], [~], [x] or [-]")
            if phase is not None and item_phase != phase:
                errors.append(f"{where(roadmap, text, m.start())}: {item} is filed under Phase {phase}")

        for path, text in texts.items():
            if path.parent.name == "archive":
                items.update(m.group(1) for m in re.finditer(r"^- \[.\] (P\d+-\d+)\b", text, flags=re.M))

    # 3. Invariants validation (The Non-Negotiables)
    invariants_path = ROOT / "docs" / "INVARIANTS.md"
    invariants = set()
    if invariants_path in texts:
        text = texts[invariants_path]
        for m in re.finditer(r"^## INV-(\d{3})\b", text, flags=re.M):
            inv_id = f"INV-{m.group(1)}"
            if inv_id in invariants:
                errors.append(f"{where(invariants_path, text, m.start())}: {inv_id} is defined twice")
            invariants.add(inv_id)

    # 4. Decisions validation (The Receipts / The Burn Book)
    decisions_path = ROOT / "docs" / "DECISIONS.md"
    decisions, supersessions, questions, tensions = set(), [], set(), set()
    if decisions_path in texts:
        text, last = texts[decisions_path], 0
        for m in re.finditer(r"^## D-(\d{3})\b([^\n]*)", text, flags=re.M):
            number = int(m.group(1))
            d_id = f"D-{m.group(1)}"
            if d_id in decisions:
                errors.append(f"{where(decisions_path, text, m.start())}: {d_id} is used twice")
            elif number < last:
                errors.append(f"{where(decisions_path, text, m.start())}: {d_id} comes after D-{last:03d}")
            decisions.add(d_id)
            last = max(last, number)
            by = re.search(r"superseded by D-(\d{3})", m.group(2))
            if by:
                supersessions.append((number, int(by.group(1)), m.start()))
        for number, by, pos in supersessions:
            if f"D-{by:03d}" in decisions and by <= number:
                errors.append(f"{where(decisions_path, text, pos)}: D-{number:03d} is superseded by an earlier "
                              f"decision, D-{by:03d}")
        for m in re.finditer(r"^(?:### Q-(\d{3})\b|- \*\*Q-(\d{3})\*\*)", text, flags=re.M):
            q_num = m.group(1) or m.group(2)
            q_id = f"Q-{q_num}"
            if q_id in questions:
                errors.append(f"{where(decisions_path, text, m.start())}: {q_id} is used twice")
            questions.add(q_id)
        last_t = 0
        for m in re.finditer(r"^### T-(\d{3})\b", text, flags=re.M):
            number = int(m.group(1))
            t_id = f"T-{m.group(1)}"
            if t_id in tensions:
                errors.append(f"{where(decisions_path, text, m.start())}: {t_id} is used twice")
            elif number < last_t:
                errors.append(f"{where(decisions_path, text, m.start())}: {t_id} comes after T-{last_t:03d}")
            tensions.add(t_id)
            last_t = max(last_t, number)

    # 5. Cross-reference, invisible character, and link validation
    for path, text in texts.items():
        for m in INVISIBLE_RE.finditer(text):
            errors.append(f"{where(path, text, m.start())}: invisible or bidirectional control character "
                          f"U+{ord(m.group(0)):04X}")
        if roadmap is not None:
            for m in ITEM_RE.finditer(text):
                if m.group(0) not in items:
                    errors.append(f"{where(path, text, m.start())}: {m.group(0)} is not in the roadmap")
        if decisions_path in texts:
            for m in DECISION_RE.finditer(text):
                if m.group(0) not in decisions:
                    errors.append(f"{where(path, text, m.start())}: {m.group(0)} is not in DECISIONS.md")
            for m in QUESTION_RE.finditer(text):
                if m.group(0) not in questions:
                    errors.append(f"{where(path, text, m.start())}: {m.group(0)} is not in DECISIONS.md's open questions")
            for m in TENSION_RE.finditer(text):
                if m.group(0) not in tensions:
                    errors.append(f"{where(path, text, m.start())}: {m.group(0)} is not in DECISIONS.md's held tensions")
        if invariants_path in texts:
            for m in INVARIANT_RE.finditer(text):
                if m.group(0) not in invariants:
                    errors.append(f"{where(path, text, m.start())}: {m.group(0)} is not in INVARIANTS.md")
        for m in LINK_RE.finditer(text):
            target = (m.group(1) or m.group(2)).split("#")[0]
            if not target or "{{" in target or re.match(r"[a-z][a-z0-9+.-]*:", target):
                continue
            if not (path.parent / target).exists():
                errors.append(f"{where(path, text, m.start())}: link to {target}, which does not exist")

    # 6. Repository Map validation in AGENTS.md
    agents = ROOT / "AGENTS.md"
    if agents.is_file() and agents.stat().st_size > AGENTS_BYTES:
        warnings.append(f"AGENTS.md: {agents.stat().st_size} bytes (limit {AGENTS_BYTES}); some agents will not see "
                        "the end of it, so move detail into docs/")
    if agents in texts:
        layout, offset = section(texts[agents], "Repository Map")
        for m in re.finditer(r"^\| `([^`]+)` \|", layout, flags=re.M):
            target_path = m.group(1)
            if "{{" not in target_path and not (ROOT / target_path).exists():
                errors.append(f"{where(agents, texts[agents], offset + m.start())}: Repository Map lists {target_path}, "
                              f"which does not exist")

    # 7. Group Chat Handoff validation (Receipt Tags & Reciprocity)
    handoff = ROOT / "docs" / "HANDOFF.md"
    if handoff in texts:
        text = texts[handoff]
        session_re = re.compile(r"^### Session (\d+)\b([^\n]*)", flags=re.M)
        sessions = [(m.group(1), (DATE_RE.search(m.group(2)) or [None])[0]) for m in session_re.finditer(text)]
        seen = set()
        for path in [handoff] + [p for p in texts if p.parent.name == "archive"]:
            for m in session_re.finditer(texts[path]):
                if m.group(1) in seen:
                    errors.append(f"{where(path, texts[path], m.start())}: a second entry for Session {m.group(1)}")
                seen.add(m.group(1))
        updated = re.search(r"Last updated:\s*(\d{4}-\d{2}-\d{2})", text)
        newest = max((d for _, d in sessions if d), default=None)
        if not updated:
            if not template:
                warnings.append("docs/HANDOFF.md: no 'Last updated: YYYY-MM-DD' line in Current state")
        elif newest and updated.group(1) < newest:
            warnings.append(f"docs/HANDOFF.md: Current state was last updated {updated.group(1)}, "
                            f"but the session log has an entry from {newest}")
        if len(sessions) > LOG_LIMIT:
            errors.append(f"docs/HANDOFF.md: {len(sessions)} session-log entries; move all but the newest "
                          f"{LOG_LIMIT} to docs/archive/")
        current, _ = section(text, "Current state")
        if current.count("\n") > CURRENT_STATE_LINES:
            errors.append(f"docs/HANDOFF.md: Current state is {current.count(chr(10))} lines (limit "
                          f"{CURRENT_STATE_LINES}); move history to the session log")

        # Reciprocal Check: Next steps must not be already completed
        next_steps, ns_offset = section(text, "Next steps")
        for m in ITEM_RE.finditer(next_steps):
            item = m.group(0)
            if item in completed_items:
                errors.append(f"{where(handoff, text, ns_offset + m.start())}: {item} is listed in Next steps, "
                              f"but is already marked completed [x] in ROADMAP.md")

        # Receipt Tag Validation: 'What works' items must carry an explicit Receipt Tag (INV-003)
        # HANDOFF.md writes it as a bold label inside Current state; a "## What works" heading works too.
        m = re.search(r"^(?:## |\*\*)What works\b.*?(?=^## |^\*\*|\Z)", text, flags=re.M | re.S)
        if not m:
            warnings.append("docs/HANDOFF.md: no 'What works' list, so its claims were not checked for a Receipt Tag")
        for line in (m.group(0) if m else "").splitlines():
            if line.strip().startswith("- "):
                if not BADGE_RE.search(line) and "{{" not in line:
                    errors.append(f"docs/HANDOFF.md: 'What works' claim lacks explicit Receipt Tag "
                                  f"([SAW_IT_MYSELF], [OBVIOUSLY], [GOSPEL], [VIBE_CHECK], [NO_RECEIPTS]): {line.strip()[:60]}")

    # 8. Reciprocal Invariant Citation Check (INV-004)
    if invariants_path in texts:
        outside_texts = {p: t for p, t in texts.items() if p != invariants_path and p.parent.name != "archive"}
        for inv in sorted(invariants):
            referenced = any(inv in t for t in outside_texts.values())
            if not referenced:
                warnings.append(f"docs/INVARIANTS.md: {inv} is defined but never cited in architecture, testing, or agents protocol")

    # 9. No Em Dashes, Seriously (INV-006: zero em dashes across all prose)
    for path, text in texts.items():
        if path.parent.name == "archive":
            continue
        prose = re.sub(r"```.*?```", "", text, flags=re.S)
        prose = re.sub(r"`[^`\n]+`", "", prose)
        for m in re.finditer(r"—", prose):
            errors.append(f"{where(path, prose, m.start())}: em dash detected in prose (INV-006 violation; use comma, semicolon, or parentheses)")

    # 10. Word density: warns, never fails, and gets louder as the cost of re-reading grows (INV-008, D-007, D-008)
    nags = []
    if decisions_path in texts:
        logs = [t for p, t in texts.items() if p == handoff or p.parent.name == "archive"]
        for cost, pos, decision, problem, survived, wording in dense_propositions(texts[decisions_path], logs):
            place = where(decisions_path, texts[decisions_path], pos)
            if cost < LOUD_COST:
                warnings.append(f"{place}: {decision}'s proposition is {problem}")
                continue
            message = (f"{place}: STILL DENSE: {decision}'s proposition is {problem}, and has survived {survived} "
                       f"session(s). At one read each, that is about {cost} wasted words")
            if cost >= NAG_COST:
                message += f'. Rewrite it now:\n      "{wording}"'
                nags.append(f"NAG   {decision} is STILL {problem} after {survived} sessions. Fix it before "
                            "adding anything else.")
            warnings.append(message)

    # 11. Code contracts: INVARIANTS.md against the Python code (INV-004, D-010)
    if invariants_path in texts:
        contracts = invariant_contracts(texts[invariants_path])
        check_code(lambda inv: where(invariants_path, texts[invariants_path], contracts[inv][0]), contracts)

    for line in errors:
        print(f"ERROR {line}")
    for line in warnings:
        print(f"WARN  {line}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s) in {len(texts)} file(s)")
    for line in nags:
        print(line)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
