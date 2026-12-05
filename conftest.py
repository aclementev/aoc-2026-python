"""Turns every `days/dayNN/answers.toml` into tests.

Each `[partN.samples]` entry becomes a test running that part on
`samples/<key>.txt`, and a recorded `answer` becomes a test against the real
input. Expected results live in data, so a new sample never needs test code.
"""

import tomllib
from collections.abc import Iterator
from pathlib import Path

import pytest

from aoc.data import day_from_path, read_input, read_sample
from aoc.runner import Answer, load_solution, solve


def pytest_collect_file(parent: pytest.Collector, file_path: Path) -> pytest.Collector | None:
    if file_path.name == "answers.toml" and day_from_path(file_path) is not None:
        return AnswersFile.from_parent(parent, path=file_path)
    return None


class AnswersFile(pytest.File):
    def collect(self) -> Iterator[pytest.Item]:
        day = day_from_path(self.path)
        assert day is not None
        spec = tomllib.loads(self.path.read_text())
        for part in (1, 2):
            section = spec.get(f"part{part}", {})
            for key, expected in section.get("samples", {}).items():
                yield AnswerCheck.from_parent(
                    self,
                    name=f"part{part}-sample{key}",
                    day=day,
                    part=part,
                    sample=int(key),
                    expected=expected,
                )
            if "answer" in section:
                item = AnswerCheck.from_parent(
                    self,
                    name=f"part{part}-input",
                    day=day,
                    part=part,
                    sample=None,
                    expected=section["answer"],
                )
                item.add_marker(pytest.mark.input)
                yield item


class WrongAnswer(Exception):
    def __init__(self, actual: Answer) -> None:
        self.actual = actual


class AnswerCheck(pytest.Item):
    def __init__(
        self, *, day: int, part: int, sample: int | None, expected: Answer, **kwargs
    ) -> None:
        super().__init__(**kwargs)
        self.day = day
        self.part = part
        self.sample = sample
        self.expected = expected

    @property
    def source(self) -> str:
        return f"samples/{self.sample}.txt" if self.sample else "input.txt"

    def runtest(self) -> None:
        if self.sample:
            text = read_sample(self.day, self.sample)
        else:
            # Inputs are gitignored, so a fresh clone legitimately lacks them.
            try:
                text = read_input(self.day)
            except FileNotFoundError as e:
                pytest.skip(str(e))
        try:
            actual = solve(load_solution(self.day), self.part, text)
        except NotImplementedError:
            pytest.skip(f"part {self.part} not implemented")
        # Compared as text so `answer = 42` and a solution returning "42" agree.
        if str(actual) != str(self.expected):
            raise WrongAnswer(actual)

    def repr_failure(self, excinfo, style=None):
        if isinstance(excinfo.value, WrongAnswer):
            return (
                f"day {self.day} part {self.part} on {self.source}: "
                f"expected {self.expected!r}, got {excinfo.value.actual!r}"
            )
        return super().repr_failure(excinfo, style=style)

    def reportinfo(self):
        return self.path, None, f"day{self.day:02}::{self.name}"
