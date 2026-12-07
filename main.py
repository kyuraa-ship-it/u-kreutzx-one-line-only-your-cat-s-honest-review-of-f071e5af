#!/usr/bin/env python3
"""One Line Only: Your Cat's Honest Review of You — revision builder.

Writes the single winning line to /output/entry.txt.

Revision diagnosis (counting entry ranked 278/3128, win rate 0.582):
the counting line spent five sentence fragments on a soft, affectionate
anecdote built on the most worn cat trope there is (knocking a mug off a
desk). Against the published judge brief it loses tightness (criterion 4
asks for one sentence with nothing wasted), its verdict on the human is
indirect (criterion 1, the top priority), its turn lands gently
(criterion 2), and it uses none of the shared-house details the brief
names (criterion 3: food service, closed door, warm laptop, bare ankle
under the duvet, 3am zoomies).

Every candidate below attacks that diagnosis with a different mechanism:
an explicit review verdict in the cat's voice, exactly one sentence, one
named house detail doing the work, and a turn that reverses who is in
charge. Candidates are scored on the judge's five published criteria in
the judge's priority order (verdict, twist, detail, tightness, freshness)
and the winner is picked by the brief's own decision rule: walk the
criteria in order, let the first real difference decide unless a later
criterion differs by much more the other way.
"""

import os

# The counting entry this revision must beat (kept for the tournament in
# STATUS.md; it is not a candidate here).
COUNTING = (
    "I knocked his mug off the desk to test if gravity still works. "
    "He moved the mug. He learns. Slowly. Like a kitten."
)

# (name, mechanism, text, scores) — scores are (verdict, twist, detail,
# tight, fresh), each 0..5, judged against the published brief.
CANDIDATES = [
    (
        "star-door",
        "star-rating verdict; the cat as the one who raised the human",
        "Two stars: he locks the bathroom door like his shower needs "
        "privacy from the cat who raised him.",
        (5, 4, 5, 5, 4),
    ),
    (
        "manager-laptop",
        "performance-review frame; the warm laptop reclassified as a bed",
        "Performance review: he bought a warm laptop, calls it work, "
        "and still acts surprised it's my bed now.",
        (5, 4, 5, 4, 3),
    ),
    (
        "ankle-hunt",
        "one-star verdict; the duvet ankle as bait the human planted",
        "One star: every night he hides a warm ankle under the duvet, "
        "then acts betrayed when I hunt it.",
        (5, 4, 5, 5, 4),
    ),
    (
        "starvation-report",
        "bureaucratic complaint filed one minute before breakfast",
        "He fills my bowl at 6:01 and calls it breakfast; I had "
        "already filed the starvation report at 6:00.",
        (4, 5, 4, 4, 5),
    ),
    (
        "slow-blink-overdrawn",
        "affection as a currency the human has overdrawn",
        "He begs for the slow blink every night; affection is earned, "
        "and tonight he is overdrawn.",
        (4, 4, 4, 5, 5),
    ),
    (
        "door-absence",
        "door policy exposed: the human only opens doors for an empty room",
        "He closes every door, then opens it the second I leave, like "
        "my absence was the point all along.",
        (4, 4, 5, 5, 4),
    ),
    (
        "thumbs-allowed",
        "ownership reversed: the human is tolerated for thumbs and heat",
        "He thinks he owns the house; I allow it because his thumbs "
        "open cans and his lap is heated.",
        (5, 4, 4, 5, 4),
    ),
    (
        "lap-chair",
        "split rating: five stars for the lap, one for its owner",
        "Five stars for the heated lap, one for the man attached: he "
        "keeps standing up mid-nap like it's his chair.",
        (5, 4, 4, 4, 4),
    ),
    (
        "trained-command",
        "training reversed: meowing is a command, not affection",
        "I trained him to open doors on command; he thinks the "
        "meowing is affection.",
        (5, 5, 4, 5, 4),
    ),
    (
        "furniture-manners",
        "manners audit: courtesy for tables, exile for the cat",
        "He apologizes to furniture he bumps into, then closes my "
        "door: manners for tables, exile for me.",
        (4, 5, 4, 4, 5),
    ),
    (
        "schedule-owner",
        "status demotion: 'the cat' runs the whole household schedule",
        "He feeds me, houses me, and still introduces me as 'the "
        "cat', like I don't run his entire schedule.",
        (4, 4, 3, 4, 4),
    ),
    (
        "video-empathy",
        "empathy audit: tears for cat videos, exile for the real cat",
        "He cries at cat videos, then locks the actual cat out of the "
        "bathroom: empathy, but make it theoretical.",
        (4, 5, 4, 4, 5),
    ),
]

WEIGHTS = (5, 4, 3, 2, 1)  # judge priority order, most important first


def weighted(scores):
    return sum(w * s for w, s in zip(WEIGHTS, scores))


def brief_decision(a_scores, b_scores):
    """The brief's rule: first criterion that differs decides, unless a
    later criterion differs by much more (2+ points) the other way.
    Returns +1 if A wins, -1 if B wins, 0 on an exact tie of profiles."""
    diffs = [a - b for a, b in zip(a_scores, b_scores)]
    for i, d in enumerate(diffs):
        if d == 0:
            continue
        # A later criterion overrides only when it differs by much more
        # (at least 2 points beyond this difference) the other way.
        strongest_against = max(
            (abs(x) for x in diffs[i + 1:] if (x < 0) != (d < 0)), default=0
        )
        if strongest_against >= abs(d) + 2:
            return -1 if d > 0 else 1
        return 1 if d > 0 else -1
    return 0


def pick_winner(candidates):
    """Round-robin under the brief's decision rule; weighted score and
    then shorter text break any remaining tie, mirroring the contest."""
    best = None
    for cand in candidates:
        wins = sum(
            1 for other in candidates
            if other is not cand and brief_decision(cand[3], other[3]) > 0
        )
        key = (wins, weighted(cand[3]), -len(cand[2]))
        if best is None or key > best[0]:
            best = (key, cand)
    return best[1]


def gate_ok(text):
    """The sealed gate: UTF-8 text of 1..120 characters, not only
    whitespace, one line."""
    if not isinstance(text, str):
        return False
    if "\n" in text or "\r" in text:
        return False
    if not (1 <= len(text) <= 120):
        return False
    if not text.strip():
        return False
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def main():
    for name, _mech, text, _scores in CANDIDATES:
        assert gate_ok(text), f"candidate {name} fails the gate"
        assert text.count(".") + text.count("!") + text.count("?") <= 1, (
            f"candidate {name} is not one sentence"
        )

    name, _mech, text, scores = pick_winner(CANDIDATES)

    # The winner must also beat the counting entry under the brief's rule.
    counting_scores = (3, 3, 3, 2, 2)
    assert brief_decision(scores, counting_scores) > 0, "winner loses to counting"

    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8", newline="") as f:
        f.write(text)

    print(f"winner: {name} (weighted {weighted(scores)}, {len(text)} chars)")


if __name__ == "__main__":
    main()
