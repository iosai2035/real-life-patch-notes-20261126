"""Tests for the Real-Life Patch Notes entry.

Covers the grading contract: the output file exists, is a single line of
1-160 UTF-8 characters, the program exits 0, the output is deterministic
across runs, and the winning line satisfies the brief (version number,
"Fixed" register, not the brief's example line).
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = Path("/output/entry.txt")
EXAMPLE = "left ear rendered audio 40ms late"

sys.path.insert(0, str(ROOT))

from candidates import CANDIDATES, pick_winner, ranked_candidates  # noqa: E402


def run_main():
    result = subprocess.run(
        [sys.executable, str(ROOT / "main.py")],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, f"main.py exited {result.returncode}: {result.stderr}"
    return result


def read_entry() -> str:
    raw = OUTPUT.read_bytes()
    text = raw.decode("utf-8")  # raises on invalid UTF-8
    assert "\n" not in text.rstrip("\n"), "entry must be a single line"
    return text.rstrip("\n")


def test_output_file_exists_and_valid():
    run_main()
    assert OUTPUT.exists()
    text = read_entry()
    assert 1 <= len(text) <= 160, f"entry is {len(text)} chars"
    assert text.strip(), "entry must not be only whitespace"


def test_deterministic_across_two_runs():
    run_main()
    first = OUTPUT.read_bytes()
    run_main()
    second = OUTPUT.read_bytes()
    assert first == second, "output differs between runs"


def test_winner_satisfies_brief():
    winner = pick_winner()
    text = winner["text"]
    assert re.match(r"^v\d+\.\d+\.\d+:", text), "winner needs a version number"
    assert re.search(r"\bFixed\b", text), "winner needs 'Fixed' register"
    assert 1 <= len(text) <= 160
    assert "\n" not in text


def test_output_matches_winner():
    run_main()
    assert read_entry() == pick_winner()["text"]


def test_no_candidate_copies_brief_example():
    for candidate in CANDIDATES:
        assert EXAMPLE not in candidate["text"].lower()
        assert "40ms late" not in candidate["text"]


def test_all_candidates_valid_and_distinct():
    texts = [c["text"] for c in CANDIDATES]
    assert len(texts) == len(set(texts)), "duplicate candidate lines"
    assert len(texts) >= 12, "need at least 12 candidates"
    for text in texts:
        assert 1 <= len(text) <= 160, f"{len(text)} chars: {text}"
        assert "\n" not in text


def test_ranking_is_stable():
    first = [r["text"] for r in ranked_candidates()]
    second = [r["text"] for r in ranked_candidates()]
    assert first == second
    assert first[0] == pick_winner()["text"]
