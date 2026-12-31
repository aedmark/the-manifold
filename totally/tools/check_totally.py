#!/usr/bin/env python3
"""Check the Totally documentation contracts for structural integrity and Receipt Tag validity.

    python3 tools/check_totally.py              # from within totally/ or repo root
    python3 tools/check_totally.py --template   # template mode: {{placeholders}} allowed
    python3 tools/check_totally.py --record -- COMMAND   # run COMMAND from the edition's root and keep a receipt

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
     - Code contracts (D-010, D-012): invariants cited in comments and docstrings exist; a constant whose line cites an
       invariant has a number that invariant states; files named under Enforcement exist and cite the invariant
       (warning). Python is parsed; the languages in LANGUAGES are scanned for comments.
     - Python, Node, Go, and Rust files named under Enforcement import only the standard library where the invariant
       says so (D-013).
     - Receipts (D-011): a claim in docs/HANDOFF.md that names a recorded command agrees with its last recorded run.
       Only --record runs anything.
     - No Em Dashes, Seriously (INV-006): zero em dashes across all prose.

Standard library only (INV-001).
"""
import ast
import bisect
import datetime
import io
import json
import math
import os
import re
import shlex
import subprocess
import sys
import tokenize
import warnings as python_warnings
from collections import deque
from functools import lru_cache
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

# Code contracts (D-010). Folders that hold other people's code or build output are not read.
SKIP_DIRS = {"__pycache__", "node_modules", "site-packages", "vendor", "target", "dist", "build"}

# Languages other than Python (D-012). The standard library cannot parse them, so each entry only says what a comment
# looks like, and what else can hold the same characters without being one: strings, characters, and patterns.
# Groups: comment, skip (not a comment), nest (a block comment that nests), regex (only where a value may start),
# tick and brace (strings holding code that holds strings: `${}` in JavaScript, "$()" in shell), open (never closed).
SLASHES = r"(?P<comment>//[^\n]*|/\*.*?\*/)"
QUOTED = r'"(?:\\.|[^"\\\n])*"'
CHARACTER = r"(?<!\w)(?:u8|[uULb])?'(?:\\.[^'\n]*|[^\\'\n])'"
PATTERN = r"(?P<regex>/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/)"
HEREDOC = r"""(?<!<)<<[-~]?{space}(?P<q>['"]?)(?P<tag>[A-Za-z_]\w*)(?P=q)[^\n]*\n(?:.*?\n)??[ \t]*(?P=tag)[ \t]*(?=\n|\Z)"""
C_LIKE = rf"{SLASHES}|(?P<skip>{{}}{QUOTED}|{CHARACTER})|(?P<open>/\*)"
JAVASCRIPT = rf"{SLASHES}|(?P<skip>{QUOTED}|'(?:\\.|[^'\\\n])*')|{PATTERN}|(?P<tick>`)|(?P<brace>[{{}}])|(?P<open>/\*)"
LANGUAGES = {suffix: re.compile(pattern, flags=re.S | re.M) for suffixes, pattern in (
    (".js .mjs .cjs .jsx .ts .mts .cts .tsx", JAVASCRIPT),
    (".go", C_LIKE.format(r"`[^`]*`|")),
    (".java", C_LIKE.format(r'"""(?:\\.|[^\\])*?"""|')),
    (".c .h .cc .cpp .cxx .hh .hpp .hxx", C_LIKE.format(r'(?<!\w)(?:u8|[uUL])?R"(?P<d>[^\s()\\]*)\(.*?\)(?P=d)"|')),
    (".cs", C_LIKE.format(r'\$*(?P<d>"{3,}).*?(?P=d)|(?:@\$?|\$@)"(?:[^"]|"")*"|')),
    (".rs", rf'(?P<comment>//[^\n]*)|(?P<nest>/\*)|(?P<skip>(?<!\w)(?:b|c)?r(?P<d>#*)".*?"(?P=d)|"(?:\\.|[^"\\])*"'
            rf"|{CHARACTER})"),
    (".rb", r"(?P<comment>^=begin\b.*?^=end\b[^\n]*|#[^\n]*)|(?P<skip>" + HEREDOC.replace("{space}", "")
            + rf"|{QUOTED}|'(?:\\.|[^'\\\n])*'|%[qQwWiI]?(?:\([^)]*\)|\[[^\]]*\]|\{{[^}}]*\}}))|{PATTERN}|(?P<open>^=begin\b)"),
    (".sh .bash", r"(?P<comment>(?<![^\s;&|()])#[^\n]*)|(?P<skip>\\.|" + HEREDOC.replace("{space}", r"[ \t]*")
                  + r"""|\$'(?:\\.|[^'\\])*'|'[^']*')|(?P<tick>")|(?P<brace>[()])|(?P<open>')"""),
) for suffix in suffixes.split()}
BEFORE_PATTERN_RE = re.compile(r"(?:^|[(,=:\[!&|?{;+*%~^-]|=>|\b(?:return|typeof|case|in|of|delete|void|throw|new|else|do|"
                               r"yield|await|if|unless|when|and|or|not|while|until|then))$")
TEMPLATE_RES = {"`": re.compile(r"(?:[^`\\$]|\\.|\$(?!\{))*(`|\$\{|\Z)", flags=re.S),
                '"': re.compile(r'(?:[^"\\$]|\\.|\$(?!\())*("|\$\(|\Z)', flags=re.S)}
DIGITS = r"0[xX][\da-fA-F_']+|0[bB][01_']+|0[oO][0-7_']+|\d[\d_']*(?:\.\d[\d_']*)?(?:[eE][+-]?\d+)?"
SET_NUMBER_RE = re.compile(
    r"(?:(?:\b(?:const|var|let|static)\s+)?(?P<name>[A-Za-z_$][\w$]*)(?:\s*:[^=:]+|\s+[\w.*]+)??\s*(?<![=!<>+\-*/%&|^~:]):?="
    r"|^\s*(?P<key>[A-Za-z_$][\w$]*):(?!:)|^\s*#\s*define\s+(?P<macro>\w+)\s)"
    rf"\s*(?P<sign>-?)\s*(?P<number>{DIGITS})(?:[uUlLfFdDmMn]{{0,3}}|_?(?:[iu](?:8|16|32|64|128|size)|f32|f64))"
    r"(?:\s+as\s+const)?\s*[;,]?\s*$")
# Imports (D-013). Python lists its own standard library. Node's modules are listed here; some need "node:" in front. In
# Go, a standard package has no dot in the first part of its path. In Rust, the standard library is a few crates.
NODE_SUFFIXES = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx")
NODE_MODULE_RE = re.compile(r"node:.+|_(?:http|stream|tls)_\w+|" + "|".join("""
    assert(/strict)? async_hooks buffer child_process cluster console constants crypto dgram diagnostics_channel
    dns(/promises)? domain events fs(/promises)? https? http2 inspector(/promises)? module net os path(/posix|/win32)?
    perf_hooks process punycode querystring readline(/promises)? repl stream(/consumers|/promises|/web)? string_decoder
    sys timers(/promises)? tls trace_events tty url util(/types)? v8 vm wasi worker_threads zlib""".split()))
NODE_IMPORT_RE = re.compile(r'(?<![.\w$])(?:(?:import|require)\s*\(\s*|(?:import|from)\s*)(?=")')
ARGUMENT_END_RE = re.compile(r"\s*[),]")
GO_IMPORT_RE = re.compile(r'(?:^|;)[ \t]*import\b\s*(?:\([^)]*\)|[\w.]*\s*")', flags=re.M)
RUST_STANDARD = {"std", "core", "alloc", "proc_macro", "test"}
RUST_USE_RE = re.compile(r"\buse\s+((?:::\s*)?[\w{][^;]*);")
RUST_CRATE_RE = re.compile(r"\bextern\s+crate\s+(\w+)")
RUST_MOD_RE = re.compile(r"\bmod\s+(\w+)\s*;")
RUST_NAMED_RE = re.compile(r"\b(?:mod|enum|struct|trait|type|union)\s+(\w+)")
RUST_CALLED_RE = re.compile(r"\b(?:fn|macro_rules!)\s+(\w+)")
RUST_PATH_RE = re.compile(r"(?<![\w:.$])(?:::\s*)?([a-z_]\w*)\s*::")
OUTSIDE, UNKNOWN = "outside", "unknown"
CODE_PATH_RE = re.compile(r"`((?:[\w.-]+/)*[\w.-]+\.py|(?:[\w.-]+/)+[\w.-]+\.\w+)`")
NUMBER_RE = re.compile(r"(?<![\w.])(?<![A-Za-z]-)\d+(?:,\d{3})*(?:\.\d+)?")

# Receipts (INV-003, D-011): what --record keeps about a run, and how a claim is compared with it.
RECEIPTS = "docs/receipts.jsonl"
RECEIPT_LINES = 20
RECEIPT_WIDTH = 200
COUNT_RE = re.compile(r"\b(\d+)\s+(?:tests?\s+)?(pass|fail|error|warn|skip|test)|"
                      r"\b(pass|fail|error|warn|skip|test)\w*(?: run)?(?::\s+|=)(\d+)|^[#ℹ] (pass|fail|skip|test)\w* (\d+)",
                      flags=re.I | re.M)
OBSERVED_RE = re.compile(r"\[(?:OBSERVED|SAW_IT_MYSELF)\]")
NOT_RUN_RE = re.compile(r"\[(?:UNTESTED|NO_RECEIPTS|HYPOTHESIS|VIBE_CHECK)\]")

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


def repository_files():
    """Yield every file under ROOT, leaving out hidden folders, virtual environments, and SKIP_DIRS."""
    for folder, subfolders, names in os.walk(ROOT):
        subfolders[:] = sorted(d for d in subfolders if not d.startswith(".") and d not in SKIP_DIRS
                               and not os.path.exists(os.path.join(folder, d, "pyvenv.cfg")))
        yield from (Path(folder, n) for n in sorted(names))


def code_files() -> list:
    """Return every repository file in a known language."""
    return [p for p in repository_files()
            if (p.suffix == ".py" or p.suffix in LANGUAGES) and not p.name.endswith(".min.js")]


def scan_comments(text: str, language: re.Pattern) -> tuple:
    """Return (the code with comments and strings blanked out, {line: comment text on it}).

    Raises SyntaxError when a comment, string, or template is never closed, since the rest cannot be trusted.
    """
    code, comments, before, pos, templates, line_at, counted = [], {}, "", 0, [], 1, 0

    def unclosed(at):
        return SyntaxError("never closed", ("", text.count("\n", 0, at) + 1, 0, ""))

    def template(quote, at):
        # From inside a string that can hold code: go to its end, or to the code it holds.
        m = TEMPLATE_RES[quote].match(text, at)
        if not m.group(1):
            raise unclosed(at)
        if m.group(1) != quote:
            templates.append([quote, 0])
        return m.end()

    while True:
        m = language.search(text, pos)
        plain = text[pos:m.start() if m else len(text)]
        code.append(plain)
        before = plain.rstrip()[-20:] or before
        if not m:
            break
        kind, start, end = m.lastgroup, m.start(), m.end()
        if kind == "open":
            raise unclosed(start)
        if kind == "nest":
            depth = 1
            while depth:
                edge = re.compile(r"/\*|\*/").search(text, end)
                if not edge:
                    raise unclosed(start)
                depth += 1 if edge.group() == "/*" else -1
                end = edge.end()
            kind = "comment"
        elif kind == "regex" and not BEFORE_PATTERN_RE.search(before):
            kind, end = "code", start + 1
        elif kind == "tick":
            end = template(m.group(), end)
        elif kind == "brace":
            if templates and m.group() in "})" and not templates[-1][1]:
                end, kind = template(templates.pop()[0], end), "tick"
            else:
                if templates:
                    templates[-1][1] += 1 if m.group() in "{(" else -1
                kind = "code"
        found = text[start:end]
        if kind == "code":
            code.append(found)
            before = found
        else:
            code.append(re.sub(r"[^\n]", " ", found) if kind == "comment" else '"' + re.sub(r"[^\n]", " ", found[1:]))
            if kind == "comment":
                line_at, counted = line_at + text.count("\n", counted, start), start
                for n, line in enumerate(found.split("\n"), line_at):
                    comments[n] = f"{comments.get(n, '')} {line}"
            else:
                before = found[-1] if found.endswith(("${", "$(")) else '"'
        pos = end
    if templates:
        raise unclosed(len(text))
    return "".join(code), comments


def scanned_constants(code: str) -> list:
    """Return (name, value, line) for each line that ends by giving a name a plain number."""
    found = []
    for n, line in enumerate(code.split("\n"), 1):
        m = SET_NUMBER_RE.search(line)
        digits = re.sub(r"[_']", "", m.group("number")) if m else ""
        if not m or re.match(r"0\d", digits):  # 0100 is 64 in some languages and 100 in others
            continue
        value = int(digits, 0) if re.fullmatch(r"0[xXbBoO].*|\d+", digits) else float(digits)
        found.append((m.group("name") or m.group("key") or m.group("macro"), -value if m.group("sign") else value, n))
    return found


def read_code(path: Path) -> tuple:
    """Return ({line: invariants cited there}, {line: comment}, [(name, value, line) of each constant])."""
    if path.suffix == ".py":
        tree, cited, comments = parse_python(path)
        return cited, comments, numeric_constants(tree)
    code, comments = scan_comments(path.read_text(encoding="utf-8", errors="replace"), LANGUAGES[path.suffix])
    cited = {n: re.findall(r"\bINV-\d{3}\b", comment) for n, comment in comments.items()}
    return {n: ids for n, ids in cited.items() if ids}, comments, scanned_constants(code)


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


def python_imports(path: Path, home: Path):
    """Yield (line, module, where it leads) for each import in a Python file; local modules are looked up in `home`."""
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
            if (home / f"{name}.py").is_file():
                yield node.lineno, name, [home / f"{name}.py"]
            elif (home / name).is_dir():
                yield node.lineno, name, sorted((home / name).rglob("*.py"))
            else:
                yield node.lineno, name, OUTSIDE


def node_imports(path: Path, text: str, code: str):
    """Yield (position, module, where it leads) for each import, export, or require() that names a module in quotes."""
    for m in NODE_IMPORT_RE.finditer(code):
        start = m.end() + 1
        if "(" in m.group() and not ARGUMENT_END_RE.match(code, start):  # worked out at run time
            continue
        name = text[start:text.find(text[start - 1], start)]
        if text[start - 1] not in "\"'`" or text[start - 1] == "`" and "${" in name or NODE_MODULE_RE.fullmatch(name):
            continue
        leads = OUTSIDE
        if name.startswith(("#", "@/", "~", "/")):  # an alias, whose meaning is in some tool's settings
            leads = UNKNOWN
        elif re.match(r"\.\.?(?:/|$)", name):
            base = os.path.normpath(path.parent / name)
            stem = re.sub(r"\.([mc]?)js$", r".\1ts", base)
            files = [Path(f) for f in [base, stem, re.sub(r"\.js$", ".tsx", base)]
                     + [base + end for end in (*NODE_SUFFIXES, ".d.ts", ".json")]
                     + [os.path.join(base, "index" + end) for end in NODE_SUFFIXES] if os.path.isfile(f)]
            if "node_modules" not in Path(os.path.relpath(base, ROOT)).parts:
                leads = files[:1] if files and files[0].suffix in (*NODE_SUFFIXES, ".json") else UNKNOWN
        yield start, name, leads


@lru_cache(maxsize=None)
def manifests(name: str) -> list:
    """Return (folder, text) of every file called `name` in the repository."""
    return [(p.parent, read(p)) for p in repository_files() if p.name == name]


def go_imports(path: Path, text: str, code: str):
    """Yield (position, package, where it leads) for each import in a Go file."""
    modules, needed = {}, ""
    for folder, settings in manifests("go.mod"):
        m = re.search(r'^\s*module\s+"?([^\s"]+)', settings, flags=re.M)
        if m:
            modules[m.group(1)] = folder
        if folder in path.parents:
            needed = settings
    for block in GO_IMPORT_RE.finditer(code):
        for quote in re.finditer('"', block.group()):
            start = block.start() + quote.end()
            name = text[start:text.find(text[start - 1], start)]
            inside = [m for m in modules if f"{name}/".startswith(f"{m}/")]
            if inside or name.startswith("."):
                module = max(inside, key=len, default="")
                folder = modules[module] / name[len(module):].strip("/") if inside else path.parent / name
                yield start, name, [f for f in sorted(folder.glob("*.go")) if not f.stem.endswith("_test")] or UNKNOWN
            elif name == "C" or "." in name.split("/")[0] or re.search(
                    rf"^\s*(?:require\s+|replace\s+)?{re.escape(name.split('/')[0])}(?:/\S*)?\s+(?:v\d|=>)", needed, flags=re.M):
                yield start, name, OUTSIDE


def cargo_names(settings: str) -> tuple:
    """Return (names this Cargo.toml gives its own crate, names it gives its dependencies)."""
    own, needed, table = set(), set(), ""
    for line in settings.splitlines():
        header = re.match(r"\s*\[+\s*(.+?)\s*\]+\s*(?:#|$)", line)
        key = re.match(r"""\s*["']?([\w-]+)["']?\s*[.=]\s*(?:["']([\w-]+)["'])?""", line)
        if header:
            table = header.group(1)
            m = re.search(r"dependencies\.[\"']?([\w-]+)[\"']?$", table)
            if m and not table.startswith("workspace"):
                needed.add(m.group(1))
        elif key and table in ("package", "lib") and key.group(1) == "name" and key.group(2):
            own.add(key.group(2))
        elif key and table.endswith("dependencies") and not table.startswith("workspace"):
            needed.add(key.group(1))
    return {n.replace("-", "_") for n in own}, {n.replace("-", "_") for n in needed}


def rust_paths(tree: str) -> list:
    """Return ([each name in the path], the name it is used by) for every path in a `use`: a::{b, c as d} holds two."""
    found, outer, path = [], [[]], []
    for token in [*re.findall(r"\w+|[{},*]", tree), ","]:
        if token == "{":
            outer.append(path)
        elif token not in ",}":
            path = [*path, token]
        else:
            if path and path != outer[-1]:
                names, alias = (path[:-2], path[-1]) if "as" in path else (path, "")
                last = {"self": names[-2:][0], "*": names[0]}.get(names[-1], names[-1])
                found.append((names, alias or last))
            closed = token == "}" and len(outer) > 1 and outer.pop()
            path = [] if closed is not False else list(outer[-1])
    return found


def rust_module(folder: Path, names: list) -> list:
    """Return the file of the deepest module that `names` leads to from `folder`, as a list of one, or an empty list."""
    found = []
    for name in names:
        files = [f for f in (folder / f"{name}.rs", folder / name / "mod.rs") if f.is_file()]
        if not files:
            break
        found, folder = files[:1], folder / name
    return found


def rust_imports(path: Path, text: str, code: str):
    """Yield (position, crate, where it leads) for each crate or module a Rust file names."""
    crates, needed, root = {}, set(), path.parent
    for folder, settings in manifests("Cargo.toml"):
        own, dependencies = cargo_names(settings)
        crates.update(dict.fromkeys(own, folder / "src"))
        if own and folder in path.parents:
            needed, root = own | dependencies, folder / "src"
    code = code.replace("r#", "  ")
    here = path.parent if path.stem in ("lib", "main", "mod") else path.parent / path.stem
    uses = [(m.start(1), names, name) for m in RUST_USE_RE.finditer(code) for names, name in rust_paths(m.group(1))]
    local = set(RUST_NAMED_RE.findall(code)) | {name for _, names, name in uses if name != names[0]}
    called = set(RUST_CALLED_RE.findall(code))
    rest = RUST_USE_RE.sub(lambda m: " " * len(m.group()), code)
    crate_names = [(m.start(1), m.group(1)) for m in RUST_CRATE_RE.finditer(code)]
    crate_names += [(m.start(1), m.group(1)) for m in RUST_PATH_RE.finditer(rest) if m.group(1) in needed - local]
    for m in RUST_MOD_RE.finditer(code):
        yield m.start(1), m.group(1), rust_module(here, [m.group(1)]) or UNKNOWN
    for start, names, _ in uses:
        first = names[0]
        if first in ("crate", "self", "super"):
            folder = {"crate": root, "self": here, "super": here.parent}[first]
            yield start, first, rust_module(folder, names[1:])
        elif first in local:  # the name can still mean the crate elsewhere in the file
            if first in needed and first not in crates and first not in RUST_STANDARD:
                yield start, first, UNKNOWN
        elif not first[0].isupper() and not (len(names) == 1 and first in called):  # a type, or this file's own macro
            crate_names.append((start, first))
    for start, name in crate_names:
        if name in crates:
            yield start, name, [crates[name] / "lib.rs"] if (crates[name] / "lib.rs").is_file() else UNKNOWN
        elif name not in RUST_STANDARD | {"self"}:
            # Cargo builds only what Cargo.toml lists, but a listed package can have another name in the code.
            yield start, name, OUTSIDE if name in needed or not needed else UNKNOWN


def outside_imports(start: Path) -> list:
    """Return (file, line, module, OUTSIDE or UNKNOWN) for imports beyond the standard library, following local modules."""
    found, queue, seen = set(), [start], set()
    while queue:
        path = queue.pop()
        if path in seen or path.suffix == ".json":
            continue
        seen.add(path)
        if path.suffix == ".py":
            imports = python_imports(path, start.parent)
        else:
            text = path.read_text(encoding="utf-8", errors="replace")
            reader = {".go": go_imports, ".rs": rust_imports}.get(path.suffix, node_imports)
            ends = [m.start() for m in re.finditer("\n", text)]
            imports = ((bisect.bisect_left(ends, position) + 1, name, leads) for position, name, leads
                       in reader(path, text, scan_comments(text, LANGUAGES[path.suffix])[0]))
        for line, name, leads in imports:
            if leads in (OUTSIDE, UNKNOWN):
                found.add((path, line, name, leads))
            else:
                queue += leads
    return sorted(found)


def check_code(place, contracts: dict):
    """Compare docs/INVARIANTS.md with the code, in both directions (D-010, D-012). `place` gives an entry's location."""
    def at(path, line):
        return f"{Path(os.path.relpath(path, ROOT)).as_posix()}:{line}"

    named = {}
    for inv, (_, _, enforcement) in contracts.items():
        for target in CODE_PATH_RE.findall(re.sub(r"\[[^\]]*\]\([^)]*\)", "", enforcement)):
            if (ROOT / target).is_file():
                named.setdefault(ROOT / target, []).append(inv)
            else:
                errors.append(f"{place(inv)}: {inv} says {target} enforces it, but that file does not exist")

    for path in sorted({p for p in named if p.suffix == ".py" or p.suffix in LANGUAGES} | set(code_files())):
        invariants = named.get(path, [])
        try:
            if not invariants and b"INV-" not in path.read_bytes():
                continue
            cited, comments, constants = read_code(path)
        except (SyntaxError, ValueError, RecursionError, OSError, tokenize.TokenError) as e:
            message = f"{at(path, getattr(e, 'lineno', None) or 1)}: not checked against INVARIANTS.md; it cannot be read from here on"
            (errors if invariants else warnings).append(message)
            continue
        for line, ids in sorted(cited.items()):
            for inv in ids:
                if inv not in contracts:
                    errors.append(f"{at(path, line)}: {inv} is not in INVARIANTS.md")
        for name, value, line in constants:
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
            if path.suffix not in (".py", ".go", ".rs", *NODE_SUFFIXES):
                warnings.append(f"{at(path, 1)}: imports not checked against {inv}; only Python, Node, Go, and Rust "
                                f"imports can be")
                continue
            if path.suffix == ".py" and not hasattr(sys, "stdlib_module_names"):
                warnings.append(f"{at(path, 1)}: imports not checked against {inv}; that needs Python 3.10 or newer")
                continue
            try:
                for source, line, module, leads in outside_imports(path):
                    if leads == OUTSIDE:
                        errors.append(f"{at(source, line)}: imports {module}, which is outside the standard library ({inv})")
                    else:
                        warnings.append(f"{at(source, line)}: imports {module}, which cannot be followed to a file in "
                                        f"this repository, so it is not checked against {inv}")
            except (SyntaxError, ValueError, RecursionError, OSError, tokenize.TokenError):
                errors.append(f"{at(path, 1)}: imports not checked against {inv}; a module it uses cannot be read")


def counts(text: str) -> list:
    """Return (kind, number) for each count in a test summary, such as ("pass", 27) for "27 passed"."""
    return [((a or b or c).lower(), int(x or y or z)) for x, a, b, y, c, z in COUNT_RE.findall(text)]


def load_receipts() -> dict:
    """Return {command as a tuple of words: its latest receipt}."""
    receipts, path = {}, ROOT / RECEIPTS
    if not path.is_file():
        return receipts
    for number, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        if not line.strip():
            continue
        try:
            receipt = json.loads(line)
            key = tuple(shlex.split(receipt["command"]))
            datetime.date.fromisoformat(receipt["date"])
            if type(receipt["exit"]) is not int or not all(isinstance(s, str) for s in receipt["summary"]):
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            errors.append(f"{RECEIPTS}:{number}: not a receipt; delete the line and record the command again")
            continue
        if key not in receipts or receipt["date"] >= receipts[key]["date"]:
            receipts[key] = receipt
    return receipts


def record_run(command: list) -> int:
    """Run a command from ROOT, show its output, and keep its exit code and test counts. Returns the exit code."""
    if not command:
        print("usage: --record -- COMMAND [ARGUMENT ...]", file=sys.stderr)
        return 2
    receipts = load_receipts()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 2
    try:
        process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"nothing recorded: cannot run {command[0]}: {e.strerror}", file=sys.stderr)
        return 2
    kept = deque(maxlen=RECEIPT_LINES)
    try:
        for line in process.stdout:
            print(line, end="", flush=True)
            line = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", line).strip()
            if counts(line):
                kept.append(line[:RECEIPT_WIDTH])
        code = process.wait()
    except KeyboardInterrupt:
        process.kill()
        print("nothing recorded: interrupted", file=sys.stderr)
        return 130
    receipt = {"command": shlex.join(command), "exit": code, "date": datetime.date.today().isoformat(),
               "summary": list(kept)}
    receipts[tuple(command)] = receipt
    lines = sorted(json.dumps(r, ensure_ascii=False) for r in receipts.values())
    draft = ROOT / f"{RECEIPTS}.tmp"
    draft.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(draft, ROOT / RECEIPTS)
    print(f"recorded in {RECEIPTS}: {json.dumps(receipt, ensure_ascii=False)}", file=sys.stderr)
    return code if code >= 0 else 1


def contradiction(claim: str, receipt: dict) -> str:
    """Say how a claim disagrees with a recorded run, or return an empty string."""
    ratios = [(int(a), int(b)) for a, b in re.findall(r"(?<![\w/.-])(\d+)/(\d+)(?![\w/.-])", claim)]
    claimed = counts(re.sub(r"\d+/\d+", " ", claim))
    if receipt["exit"]:
        admits = re.sub(r"\b(?:0|no|zero|without)\s+\w+", " ", claim, flags=re.I)
        if not (re.search(r"\b(?:fail|error|crash)", admits, flags=re.I) or any(a < b for a, b in ratios)
                or re.search(rf"\bexit\w*\s+(?:code\s+)?{receipt['exit']}\b", claim, flags=re.I)):
            return f"it exited {receipt['exit']}, and the claim does not say it failed"
    recorded = counts("\n".join(receipt["summary"]))
    if not recorded:
        return ""
    by_kind = {}
    for kind, n in recorded:
        by_kind.setdefault(kind, []).append(n)
    # Several suites in one run each print a count, so a claim may give their total.
    known = {kind: {*ns, sum(ns)} for kind, ns in by_kind.items()}
    everything = {n for ns in known.values() for n in ns}
    total = sum(sum(ns) for kind, ns in by_kind.items() if kind in ("pass", "fail", "error", "skip"))
    for kind, n in claimed:
        if n not in known.get(kind, everything | {0}):
            return f"the claim counts {n} ({kind}), and the run printed: {' / '.join(receipt['summary'])}"
    for a, b in ratios:
        if a not in everything or b not in everything | {total}:
            return f"the claim says {a}/{b}, and the run printed: {' / '.join(receipt['summary'])}"
    return ""


def check_receipts(path: Path, text: str):
    """Compare the claims under Verified and What works with the recorded runs (INV-003, D-011)."""
    receipts = load_receipts()
    updated = re.search(r"Last updated:\s*(\d{4}-\d{2}-\d{2})", text)
    for label in ("Verified", "What works"):
        block = re.search(rf"^(?:## |\*\*){label}\b.*?(?=^## |^\*\*|\Z)", text, flags=re.M | re.S)
        for m in re.finditer(r"^(\||- )(.*)$", block.group(0) if block else "", flags=re.M):
            row, line = m.group(1) == "|", m.group(2)
            if "{{" in line or not (OBSERVED_RE.search(line) or NOT_RUN_RE.search(line)):
                continue
            place = where(path, text, block.start() + m.start())
            suite = re.split(r"(?<!\\)\|", line)[0].strip() if row else ""
            for span in re.findall(r"`([^`]+)`", suite if row else line):
                span = span.replace("\\|", "|")
                try:
                    command = tuple(shlex.split(span))
                except ValueError:
                    continue
                # This checker cannot vouch for itself, and running it is already the proof.
                if any(Path(word).name == Path(__file__).name for word in command):
                    continue
                receipt = receipts.get(command)
                if not OBSERVED_RE.search(line):
                    if receipt and row:
                        warnings.append(f"{place}: `{span}` is tagged as not run, but a run on {receipt['date']} is recorded")
                    continue
                if not receipt:
                    if row and suite == f"`{span}`":
                        warnings.append(f"{place}: no recorded run of `{span}`; run it with --record, or change the tag")
                    continue
                claim = line.replace(f"`{span}`", " ")
                problem = contradiction(claim, receipt)
                if problem:
                    errors.append(f"{place}: the claim about `{span}` does not match the run on {receipt['date']}: {problem}")
                elif updated and receipt["date"] < updated.group(1) and receipt["date"] not in line:
                    warnings.append(f"{place}: `{span}` last ran on {receipt['date']}, before this handoff was updated; "
                                    "run it again with --record, or put that date in the claim")


def main():
    if "--record" in sys.argv[1:2]:
        return record_run(sys.argv[3:] if sys.argv[2:3] == ["--"] else sys.argv[2:])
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

    # 11. Receipts: the handoff's claims against recorded runs (INV-003, D-011)
    if handoff in texts:
        check_receipts(handoff, texts[handoff])

    # 12. Code contracts: INVARIANTS.md against the code (INV-004, D-010, D-012)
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
