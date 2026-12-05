from types import ModuleType

import pytest

from aoc import runner
from aoc.data import DAYS, day_from_path


def test_day_from_path():
    assert day_from_path(DAYS / "day03" / "solution.py") == 3
    assert day_from_path(DAYS / "day12") == 12
    assert day_from_path(DAYS) is None


@pytest.mark.parametrize(
    ("seconds", "text"), [(0.000_012, "12µs"), (0.0123, "12.30ms"), (2.5, "2.50s")]
)
def test_format_duration(seconds, text):
    assert runner.format_duration(seconds) == text


def test_run_skips_unimplemented_parts(monkeypatch, capsys):
    def part2(text):
        raise NotImplementedError

    module = ModuleType("fake_solution")
    module.__dict__.update(part1=lambda text: len(text), part2=part2)
    monkeypatch.setattr(runner, "read_input", lambda day: "abc")

    assert runner.run(1, module=module) == {1: 3}
    out = capsys.readouterr().out
    assert "part 1: 3" in out
    assert "part 2: not implemented" in out
