#!/usr/bin/env python3
"""One Line Only: Your Cat's Honest Review of You.

Writes the single winning line to /output/entry.txt. The winner is picked
by a small deterministic tournament: each candidate is scored on the
judge's five published criteria, weighted in the judge's priority order
(verdict clarity > twist > one concrete detail > tightness > freshness).
Exact ties go to the shorter text, mirroring the contest tie-break.
"""

import os

# (name, text, scores) — scores are (verdict, twist, detail, tight, fresh),
# each 0..5, judged against the published brief.
CANDIDATES = [
    (
        "mug-gravity",
        "I knocked his mug off the desk to test if gravity still works. "
        "He moved the mug. He learns. Slowly. Like a kitten.",
        (5, 5, 5, 4, 5),
    ),
    (
        "mutual-hobbies",
        "He thinks my 3am hallway sprint is the problem. I think his closed "
        "bedroom door is. We both keep our hobbies.",
        (4, 4, 4, 4, 4),
    ),
    (
        "performance-reviews",
        "Management review: dinner's late, doors stay shut, and the 3am "
        "performance reviews continue until morale improves.",
        (5, 5, 3, 3, 4),
    ),
    (
        "slow-blink",
        "Dinner is late, the door is shut, and yet he expects the slow "
        "blink. The audacity. The slow blink is earned.",
        (4, 3, 4, 4, 5),
    ),
    (
        "laptop-kitten",
        "I sit on his laptop to test his priorities. He bought a second "
        "screen. He learns. Slowly. Like a kitten.",
        (5, 4, 5, 5, 3),
    ),
]

WEIGHTS = (5, 4, 3, 2, 1)  # judge priority order, most important first


def weighted(scores):
    return sum(w * s for w, s in zip(WEIGHTS, scores))


def pick_winner(candidates):
    # Highest weighted score wins; an exact tie goes to the shorter text.
    return max(candidates, key=lambda c: (weighted(c[2]), -len(c[1])))


def main():
    name, text, scores = pick_winner(CANDIDATES)

    # Tournament sanity: the winner must beat the runner-up outright on
    # weighted score, so the pick never rests on the tie-break alone.
    ranked = sorted(CANDIDATES, key=lambda c: weighted(c[2]), reverse=True)
    assert weighted(ranked[0][2]) > weighted(ranked[1][2]), "tournament tie"
    margin = weighted(ranked[0][2]) - weighted(ranked[1][2])

    # Gate self-check: one line, 1..120 UTF-8 characters, not whitespace.
    assert "\n" not in text, "entry must be one line"
    assert 1 <= len(text) <= 120, f"gate: {len(text)} chars"
    assert text.strip(), "gate: whitespace only"
    text.encode("utf-8")

    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8", newline="") as f:
        f.write(text)

    print(
        f"winner: {name} (weighted {weighted(scores)}, {len(text)} chars, "
        f"margin {margin} over {ranked[1][0]})"
    )


if __name__ == "__main__":
    main()
