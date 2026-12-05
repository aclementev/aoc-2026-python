import tomllib

import pytest

from aoc_cli import answers, puzzle, scaffold

PAGE = """
<article class="day-desc"><p>For example:</p>
<pre><code>1 &lt; <em>2</em>
</code></pre><pre><code>shared
</code></pre></article>
<article class="day-desc"><h2 id="part2">--- Part Two ---</h2>
<pre><code>shared
</code></pre><pre><code>only in two
</code></pre></article>
"""


def test_example_blocks_are_tagged_by_part():
    assert puzzle.example_blocks(PAGE) == [
        (1, "1 < 2\n"),
        (1, "shared\n"),
        (2, "shared\n"),
        (2, "only in two\n"),
    ]


def test_article_text():
    page = "<main><article><p>That's <em>not</em> the right answer; too high.</p></article></main>"
    assert puzzle.article_text(page) == "That's not the right answer; too high."


def test_resolve_day_bounds():
    with pytest.raises(puzzle.AocError):
        puzzle.resolve_day(26)
    assert puzzle.resolve_day(7) == 7


def test_sync_samples_reuses_identical_blocks(tmp_path, monkeypatch):
    monkeypatch.setattr(scaffold, "day_dir", lambda day: tmp_path)
    blocks = puzzle.example_blocks(PAGE)

    assert scaffold.sync_samples(3, blocks[:2]) == [(1, 1, True), (1, 2, True)]
    assert scaffold.sync_samples(3, blocks) == [
        (1, 1, False),
        (1, 2, False),
        (2, 2, False),
        (2, 3, True),
    ]
    assert (tmp_path / "samples" / "3.txt").read_text() == "only in two\n"


def test_placeholders_only_fill_empty_sections(tmp_path):
    path = tmp_path / "answers.toml"
    assert answers.add_placeholders(path, 1, [1, 2])
    assert not answers.add_placeholders(path, 1, [1, 2, 3])
    path.write_text(path.read_text().replace("# 1 = ", "1 = 10"))
    assert answers.add_placeholders(path, 2, [2, 3])

    text = path.read_text()
    assert "[part1.samples]\n1 = 10\n# 2 = \n\n[part2]" in text
    assert text.endswith("[part2.samples]\n# 2 = \n# 3 = \n")
    assert tomllib.loads(text)["part1"]["samples"] == {"1": 10}


def test_rejections_narrow_future_guesses(tmp_path):
    doc = answers.load(tmp_path / "missing.toml")
    answers.record_rejected(doc, 1, "100", "too_high")
    answers.record_rejected(doc, 1, "80", "too_high")
    answers.record_rejected(doc, 1, "10", "too_low")
    answers.record_rejected(doc, 1, "abc", None)

    assert answers.known_wrong(doc, 1, "abc") == "abc was already rejected"
    assert "too high" in (answers.known_wrong(doc, 1, "90") or "")
    assert "too low" in (answers.known_wrong(doc, 1, "5") or "")
    assert answers.known_wrong(doc, 1, "50") is None
    assert answers.known_wrong(doc, 2, "90") is None


def test_accepted_answer_round_trips(tmp_path):
    path = tmp_path / "answers.toml"
    doc = answers.load(path)
    answers.record_accepted(doc, 1, "1234")
    answers.save(path, doc)
    assert tomllib.loads(path.read_text())["part1"]["answer"] == 1234
    assert answers.accepted(answers.load(path), 1) == "1234"
