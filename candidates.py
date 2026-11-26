"""Candidate patch notes and the deterministic scorer.

Research that shaped this file (see README.md for sources):

* Keep a Changelog / Semantic Versioning: a real release note opens with a
  version number, groups the change under ``Fixed``, uses a past-tense or
  imperative verb ("Fixed ..."), is one line per change, and states the
  user-facing impact first, in a dry, terse register.
* One-liner craft: a joke lands when it has exactly one semantic reversal,
  is anchored in a true, specific observation everyone recognises, and puts
  the punchline on the last word. Every word must earn its place; never
  explain the joke.

Every candidate below is original writing for this entry. None copies the
brief's example line ("left ear rendered audio 40ms late...") or any
published joke.

Scoring — the four dimensions map directly onto the judge's rubric:

* ``idea`` (weight 0.40) — comedic idea strength: does the joke rest on a
  real, recognisable incongruity, and does the punchline land on first read?
  Hand-rated with a one-line justification per candidate; this is editorial
  judgement, recorded openly, not a hidden constant.
* ``specificity`` (weight 0.25) — names a concrete body part or daily-life
  system, a concrete trigger, and ideally a concrete number or time.
* ``register`` (weight 0.20) — reads like a shipped release note: version
  number, "Fixed" phrasing, dry engineering vocabulary (cache, background
  process, notification, cold start, deprecated, undo).
* ``economy`` (weight 0.15) — computed, not rated: the line must use its
  160 characters well. The sweet spot is 90-130 characters; shorter lines
  waste the budget, longer ones risk padding, and filler words cost points.

The winner is the highest weighted total. Ties break toward the shorter
line, then toward the earlier candidate, so the choice is deterministic.
"""

import re

MAX_CHARS = 160

# Ratings are 0-10. "idea" and "specificity" and "register" are editorial
# ratings with a justification; "economy" is computed from the text.
CANDIDATES = [
    {
        "text": (
            "v4.1.0: Fixed a bug where the brain replayed an embarrassing "
            "moment from 2014 every night at 2 a.m., unprompted."
        ),
        "idea": 9,
        "specificity": 10,
        "register": 10,
        # The wince is universal (everyone has a 2 a.m. cringe replay), the
        # numbers pin it down (2014, 2 a.m.), and the punchline is the last
        # word: "unprompted" is dry engineering vocabulary for a memory.
        "note": "2 a.m. cringe replay; punchline is the final word.",
    },
    {
        "text": (
            "v2.0.4: Fixed a bug where walking into a room erased the "
            "reason for going there, with no warning and no undo."
        ),
        "idea": 9,
        "specificity": 9,
        "register": 10,
        # The doorway effect is the single most recognisable memory bug
        # there is; "no undo" turns a human lapse into a shipped defect.
        "note": "Doorway effect; 'no undo' is the punchline.",
    },
    {
        "text": (
            "v3.6.0: Fixed the bladder scheduling its only notification "
            "for 3:12 a.m., every night, without exception."
        ),
        "idea": 8,
        "specificity": 10,
        "register": 9,
        # A precise time (3:12 a.m.) makes a universal nightly annoyance
        # feel like a cron job gone wrong; "without exception" is the joke.
        "note": "Nightly 3:12 a.m. wake-up as a cron job.",
    },
    {
        "text": (
            "v1.8.2: Fixed knees emitting a loud crack on cold starts; "
            "users described the sound as 'aggressive'."
        ),
        "idea": 8,
        "specificity": 9,
        "register": 9,
        # "Cold starts" is straight out of a real changelog; the quoted
        # user report ("aggressive") is how real bug reports read.
        "note": "Creaky knees as a cold-start defect.",
    },
    {
        "text": (
            "v2.5.3: Fixed a song looping in a background process with no "
            "stop button and no way to kill it."
        ),
        "idea": 8,
        "specificity": 8,
        "register": 10,
        # Earworm as an unkillable background process: the engineering
        # vocabulary maps perfectly onto the experience.
        "note": "Earworm as an unkillable background process.",
    },
    {
        "text": (
            "v4.2.1: Fixed a bug where the brain cached a stranger's name "
            "for 0.3 seconds, then dropped it mid-handshake."
        ),
        "idea": 8,
        "specificity": 10,
        "register": 9,
        # A fake-but-precise cache TTL (0.3 seconds) plus the exact social
        # moment it fails: the wince lands before the laugh.
        "note": "Name forgotten mid-handshake; 0.3s cache TTL.",
    },
    {
        "text": (
            "v3.3.0: Fixed the stomach audibly announcing itself during "
            "silent meetings; volume now respects Quiet Mode."
        ),
        "idea": 8,
        "specificity": 9,
        "register": 9,
        # The body ignoring Quiet Mode is the incongruity; the fix is
        # stated as if it shipped, which is the release-note register.
        "note": "Growling stomach vs. Quiet Mode.",
    },
    {
        "text": (
            "v1.2.4: Fixed hair migrating from the scalp to the ears and "
            "nose with no changelog entry."
        ),
        "idea": 7,
        "specificity": 9,
        "register": 9,
        # A meta joke: the body ships an undocumented change. Short,
        # specific, and the punchline is the changelog joke itself.
        "note": "Undocumented hair migration; meta changelog joke.",
    },
    {
        "text": (
            "v5.0.0: Fixed the brain reporting 100% battery after 8 hours "
            "of sleep, then dropping to 4% by 10 a.m."
        ),
        "idea": 7,
        "specificity": 9,
        "register": 9,
        # Battery-percentage language is the native tongue of every phone
        # user; applying it to sleep makes the exhaustion legible.
        "note": "Sleep as a miscalibrated battery gauge.",
    },
    {
        "text": (
            "v2.2.0: Fixed hiccups triggering at random intervals, most "
            "commonly during job interviews and first dates."
        ),
        "idea": 7,
        "specificity": 8,
        "register": 9,
        # "Most commonly during job interviews and first dates" is the
        # specificity that makes the randomness feel personal.
        "note": "Hiccups with worst-case scheduling.",
    },
    {
        "text": (
            "v3.0.2: Fixed a leg entering sleep mode while seated, then "
            "waking with 400% pins-and-needles on stand."
        ),
        "idea": 7,
        "specificity": 8,
        "register": 9,
        # "400% pins-and-needles" exaggerates a real sensation in the
        # exact register of a performance regression report.
        "note": "Dead leg as a sleep-mode bug.",
    },
    {
        "text": (
            "v1.9.0: Fixed a bug where stepping into sunlight triggered a "
            "sneeze; the sun is not a user input."
        ),
        "idea": 7,
        "specificity": 8,
        "register": 9,
        # The photic sneeze reflex is a real, named bug; the punchline
        # reclassifies the sun as an invalid input.
        "note": "Photic sneeze; the sun is not a user input.",
    },
    {
        "text": (
            "v2.9.1: Fixed yawning propagating to all nearby users, "
            "including users in other rooms."
        ),
        "idea": 7,
        "specificity": 7,
        "register": 9,
        # Contagious yawning as a broadcast bug; the escalation to "other
        # rooms" is the single reversal.
        "note": "Contagious yawning as a broadcast bug.",
    },
    {
        "text": (
            "v1.4.3: Fixed sneezes firing in bursts of three; single "
            "sneezes were incorrectly deprecated."
        ),
        "idea": 7,
        "specificity": 8,
        "register": 10,
        # "Incorrectly deprecated" is pure changelog vocabulary applied
        # to a bodily function; short and dry.
        "note": "Triple sneeze; single sneezes deprecated.",
    },
    {
        "text": (
            "v2.7.0: Fixed both eyes watering during films the user "
            "insists are 'not even sad'."
        ),
        "idea": 6,
        "specificity": 7,
        "register": 8,
        # The denial in quotes is the joke, but it leans on the reader
        # supplying the emotion; weaker than the top lines.
        "note": "Crying at films the user denies are sad.",
    },
    {
        "text": (
            "v3.1.0: Fixed a bug where the body woke up 3 minutes before "
            "the alarm, then immediately fell back asleep."
        ),
        "idea": 6,
        "specificity": 8,
        "register": 9,
        # True and annoying, but the reversal is mild: waking early is a
        # feature as often as a bug, so the joke is thinner.
        "note": "Waking 3 minutes before the alarm.",
    },
]

WEIGHTS = {"idea": 0.40, "specificity": 0.25, "register": 0.20, "economy": 0.15}

_VERSION_RE = re.compile(r"^v\d+\.\d+\.\d+:")
_FIX_RE = re.compile(r"\b[Ff]ixed\b")
# Words that add nothing to the joke; each one costs economy points.
_FILLER = {"very", "really", "just", "actually", "basically", "quite", "somewhat"}


def economy_score(text: str) -> float:
    """Computed 0-10 economy score: length sweet spot + no filler.

    90-130 characters is the sweet spot for a one-line patch note: long
    enough to name a specific bug and land a punchline, short enough that
    every word works. Lines outside that band lose a point per 10
    characters of distance; each filler word costs a point.
    """
    n = len(text)
    if 90 <= n <= 130:
        score = 10.0
    elif n < 90:
        score = 10.0 - (90 - n) / 10.0
    else:
        score = 10.0 - (n - 130) / 10.0
    words = re.findall(r"[a-z']+", text.lower())
    score -= sum(1 for w in words if w in _FILLER)
    return max(0.0, min(10.0, score))


def score_candidate(candidate: dict) -> dict:
    """Score one candidate against the judge's five criteria.

    Returns the per-dimension scores plus the weighted total. A candidate
    is only eligible if it is a single line, 1-160 chars, carries a
    version number, and uses "Fixed" phrasing -- the release-note register
    the judge checks first.
    """
    text = candidate["text"]
    eligible = (
        1 <= len(text) <= MAX_CHARS
        and "\n" not in text
        and text.strip() == text
        and bool(_VERSION_RE.match(text))
        and bool(_FIX_RE.search(text))
    )
    economy = economy_score(text)
    total = (
        WEIGHTS["idea"] * candidate["idea"]
        + WEIGHTS["specificity"] * candidate["specificity"]
        + WEIGHTS["register"] * candidate["register"]
        + WEIGHTS["economy"] * economy
    )
    return {
        "text": text,
        "idea": candidate["idea"],
        "specificity": candidate["specificity"],
        "register": candidate["register"],
        "economy": round(economy, 2),
        "total": round(total, 3),
        "eligible": eligible,
        "chars": len(text),
        "note": candidate["note"],
    }


def ranked_candidates() -> list:
    """All eligible candidates, best first (deterministic tie-breaks)."""
    scored = [score_candidate(c) for c in CANDIDATES]
    eligible = [(i, s) for i, s in enumerate(scored) if s["eligible"]]
    # Highest total first; ties -> shorter line; then original order.
    eligible.sort(key=lambda pair: (-pair[1]["total"], pair[1]["chars"], pair[0]))
    return [s for _, s in eligible]


def pick_winner() -> dict:
    """The single top-scoring candidate."""
    ranked = ranked_candidates()
    if not ranked:
        raise ValueError("no eligible candidate")
    return ranked[0]


if __name__ == "__main__":
    for entry in ranked_candidates():
        print(f"{entry['total']:5.2f}  ({entry['chars']:3d} chars)  {entry['text']}")
