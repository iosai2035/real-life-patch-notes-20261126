#!/usr/bin/env python3
"""Real-Life Patch Notes: The Comedy Changelog — entry program.

Writes the single top-scoring original patch note to /output/entry.txt.

Deterministic: no randomness, no network, no clock, no reads outside this
repository. Running it twice produces byte-identical output.
"""

import os
import sys

from candidates import pick_winner

OUTPUT_PATH = "/output/entry.txt"


def main() -> int:
    winner = pick_winner()
    # Defensive gate: never write an entry the sealed scorer would reject.
    if not 1 <= len(winner["text"]) <= 160 or "\n" in winner["text"]:
        print(f"error: winning line is invalid ({len(winner['text'])} chars)",
              file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(winner["text"] + "\n")
    print(f"winner ({winner['chars']} chars, score {winner['total']}):")
    print(winner["text"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
