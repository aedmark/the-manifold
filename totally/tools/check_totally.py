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
     - Warns on a decision's Proposition of 25 words or more, louder the longer it survives. Never fails for it.
     - No Em Dashes, Seriously (INV-006): zero em dashes across all prose.

Standard library only (re, sys, pathlib).
"""
import re
import sys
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

LOG_LIMIT = 10
CURRENT_STATE_LINES = 100
# Antigravity cuts a rules file off at 24,000 bytes (antigravity.google/docs/rules, read 2026-12-31).
AGENTS_BYTES = 24_000
# Word density (INV-008). Cost is the words over the limit times the sessions they have survived.
WORD_LIMIT = 25
LOUD_COST = 25
NAG_COST = 75

ITEM_RE = re.compile(r"\bP(\d+)-(\d+)\b")
DECISION_RE = re.compile(r"\bD-(\d{3})\b")
QUESTION_RE = re.compile(r"\bQ-(\d{3})\b")
TENSION_RE = re.compile(r"\bT-(\d{3})\b")
INVARIANT_RE = re.compile(r"\bINV-(\d{3})\b")
INVISIBLE_RE = re.compile(r"[\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)|\b(?:href|src)=\"([^\"]+)\"")
BADGE_RE = re.compile(r"\[(SAW_IT_MYSELF|OBVIOUSLY|GOSPEL|VIBE_CHECK|NO_RECEIPTS|OBSERVED|DEDUCED|CONTRACT|HYPOTHESIS|UNTESTED)\]")

errors, warnings = [], []


def read(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def where(path: Path, text: str, pos: int) -> str:
    return f"{path.relative_to(ROOT)}:{text.count(chr(10), 0, pos) + 1}"


def section(text: str, heading: str) -> tuple:
    m = re.search(rf"^## {heading}\b.*?(?=^## |\Z)", text, flags=re.M | re.S)
    return (m.group(0), m.start()) if m else ("", 0)


def dense_propositions(text: str, logs: list) -> list:
    """Return (cost, position, decision, words, extra words, sessions survived, wording) for each dense proposition.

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
        if words < WORD_LIMIT or "{{" in wording:
            continue
        decision, extra = entry.group(1), words - WORD_LIMIT + 1
        survived = sum(n > born[decision] for n in numbers) if decision in born else 0
        found.append((extra * survived, entry.start(3) + m.start(), decision, words, extra, survived, wording))
    return sorted(found)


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

        # Receipt Tag Validation: 'What works' items must carry an explicit Receipt Tag
        # HANDOFF.md writes it as a bold label inside Current state; a "## What works" heading works too.
        m = re.search(r"^(?:## |\*\*)What works\b.*?(?=^## |^\*\*|\Z)", text, flags=re.M | re.S)
        if not m:
            warnings.append("docs/HANDOFF.md: no 'What works' list, so its claims were not checked for a Receipt Tag")
        for line in (m.group(0) if m else "").splitlines():
            if line.strip().startswith("- "):
                if not BADGE_RE.search(line) and "{{" not in line:
                    errors.append(f"docs/HANDOFF.md: 'What works' claim lacks explicit Receipt Tag "
                                  f"([SAW_IT_MYSELF], [OBVIOUSLY], [GOSPEL], [VIBE_CHECK], [NO_RECEIPTS]): {line.strip()[:60]}")

    # 8. Reciprocal Invariant Citation Check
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

    # 10. Word density: warns, never fails, and gets louder as the cost of re-reading grows (INV-008, D-007)
    nags = []
    if decisions_path in texts:
        logs = [t for p, t in texts.items() if p == handoff or p.parent.name == "archive"]
        for cost, pos, decision, words, extra, survived, wording in dense_propositions(texts[decisions_path], logs):
            place = where(decisions_path, texts[decisions_path], pos)
            if cost < LOUD_COST:
                warnings.append(f"{place}: {decision}'s proposition is {words} words; keep it under {WORD_LIMIT}")
                continue
            message = (f"{place}: STILL DENSE: {decision}'s proposition is {words} words, {extra} too many, and has "
                       f"survived {survived} session(s). At one read each, that is {cost} wasted words")
            if cost >= NAG_COST:
                message += f'. Rewrite it now:\n      "{wording}"'
                nags.append(f"NAG   {decision} is STILL {words} words after {survived} sessions. Shorten it before "
                            "adding anything else.")
            warnings.append(message)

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
