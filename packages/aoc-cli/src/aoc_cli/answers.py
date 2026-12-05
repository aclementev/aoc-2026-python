"""Reading and updating `days/dayNN/answers.toml` without losing hand edits."""

import re
from pathlib import Path

import tomlkit
from tomlkit.items import Table
from tomlkit.toml_document import TOMLDocument

SKELETON = """\
# Expected results, checked by `uv run pytest`.
# Under [partN.samples], `K = expected` runs that part on samples/K.txt.
# `aoc submit` records accepted answers as `answer` and wrong ones in `rejected`.

[part1]

[part1.samples]

[part2]

[part2.samples]
"""


def load(path: Path) -> TOMLDocument:
    return tomlkit.parse(path.read_text() if path.exists() else SKELETON)


def save(path: Path, doc: TOMLDocument) -> None:
    path.write_text(tomlkit.dumps(doc))


def _part(doc: TOMLDocument, part: int) -> Table:
    return doc.setdefault(f"part{part}", tomlkit.table())


def add_placeholders(path: Path, part: int, samples: list[int]) -> bool:
    """Lists `samples` as commented-out entries, the first time a part gets any.

    Only touches an empty section: once you've filled in or deleted entries,
    re-fetching must not bring the placeholders back. Plain text editing,
    because tomlkit puts appended comments after the section's blank line.
    """
    text = path.read_text() if path.exists() else SKELETON
    header = f"[part{part}.samples]\n"
    if header not in text:
        text = text.rstrip("\n") + f"\n\n{header}"
    body_start = text.index(header) + len(header)
    next_header = re.compile(r"^\[", re.MULTILINE).search(text, body_start)
    body_end = next_header.start() if next_header else len(text)
    if text[body_start:body_end].strip():
        return False
    entries = "".join(f"# {n} = \n" for n in samples)
    path.write_text(text[:body_start] + entries + text[body_start:])
    return True


def _coerce(answer: str) -> int | str:
    return int(answer) if re.fullmatch(r"-?\d+", answer) else answer


def accepted(doc: TOMLDocument, part: int) -> str | None:
    value = _part(doc, part).get("answer")
    return None if value is None else str(value)


def rejected(doc: TOMLDocument, part: int) -> list[str]:
    return [str(v) for v in _part(doc, part).get("rejected", [])]


def record_accepted(doc: TOMLDocument, part: int, answer: str) -> None:
    _part(doc, part)["answer"] = _coerce(answer)


def record_rejected(doc: TOMLDocument, part: int, answer: str, hint: str | None) -> None:
    table = _part(doc, part)
    if "rejected" not in table:
        table["rejected"] = tomlkit.array()
    table["rejected"].append(_coerce(answer))
    # Keep only the tightest bound: any later guess outside it is wrong too.
    if hint in ("too_high", "too_low") and isinstance(value := _coerce(answer), int):
        tighter = min if hint == "too_high" else max
        table[hint] = tighter(table.get(hint, value), value)


def known_wrong(doc: TOMLDocument, part: int, answer: str) -> str | None:
    """Why `answer` is certainly wrong given earlier responses, if it is."""
    table = _part(doc, part)
    if answer in rejected(doc, part):
        return f"{answer} was already rejected"
    value = _coerce(answer)
    if isinstance(value, int):
        if "too_high" in table and value >= table["too_high"]:
            return f"{answer} is not below {table['too_high']}, which was too high"
        if "too_low" in table and value <= table["too_low"]:
            return f"{answer} is not above {table['too_low']}, which was too low"
    return None
